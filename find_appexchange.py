#!/usr/bin/env python3
"""Find Salesforce AppExchange listings (apps and the ISVs that publish them) by keyword.

AppExchange has no open public API and its pages are JavaScript rendered, so this finds
listings through Google (Serper API), restricted to appexchange.salesforce.com listing
pages, then enriches each with the publisher and rating read from the listing's metadata.

Output: one CSV row per app (name, publisher, rating, listing URL) for ISV prospecting,
partner research, or building a Marketing Cloud / Agentforce app audience.

Usage:
    python3 find_appexchange.py "marketing cloud" --pages 3 > apps.csv
"""
import argparse, csv, os, re, sys
import httpx

SERPER = "https://google.serper.dev/search"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
LISTING = "appexchange.salesforce.com/appxListingDetail"


def enrich(url: str) -> dict:
    """Pull publisher and rating from a listing page's metadata when available."""
    out = {"publisher": "", "rating": ""}
    try:
        html = httpx.get(url, timeout=15, headers={"User-Agent": UA},
                         follow_redirects=True).text
    except httpx.HTTPError:
        return out
    m = re.search(r'<meta[^>]+property=["\']og:description["\'][^>]+content=["\']([^"\']+)', html, re.I)
    if m:
        desc = m.group(1)
        pub = re.search(r"\bby\s+([A-Z0-9][\w .,&\-]{2,60})", desc)
        if pub:
            out["publisher"] = pub.group(1).strip().rstrip(".")
    m = re.search(r'(\d(?:\.\d)?)\s*(?:out of 5|stars?)', html, re.I)
    if m:
        out["rating"] = m.group(1)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description="Find Salesforce AppExchange listings by keyword.")
    ap.add_argument("keyword", help='e.g. "marketing cloud", "agentforce", "data integration"')
    ap.add_argument("--pages", type=int, default=3, help="Google result pages to sweep")
    ap.add_argument("--no-enrich", action="store_true", help="skip fetching publisher/rating")
    args = ap.parse_args()

    key = os.environ.get("SERPER_API_KEY", "")
    if not key:
        sys.exit("Set SERPER_API_KEY (free tier at https://serper.dev)")

    rows, seen = [], set()
    for page in range(1, args.pages + 1):
        body = {"q": f'site:{LISTING} {args.keyword}', "num": 10, "page": page}
        try:
            org = (httpx.post(SERPER, json=body, timeout=20,
                              headers={"X-API-KEY": key}).json() or {}).get("organic") or []
        except (httpx.HTTPError, ValueError):
            break
        if not org:
            break
        for x in org:
            link = x.get("link", "")
            if LISTING not in link or link in seen:
                continue
            seen.add(link)
            name = re.sub(r"\s*[-|]\s*AppExchange.*$", "", x.get("title", "")).strip()
            row = {"app": name, "publisher": "", "rating": "",
                   "snippet": (x.get("snippet") or "")[:200], "url": link}
            if not args.no_enrich:
                row.update(enrich(link))
            rows.append(row)

    if not rows:
        sys.stderr.write("No AppExchange listings found for that keyword.\n")
        return
    w = csv.DictWriter(sys.stdout, fieldnames=["app", "publisher", "rating", "snippet", "url"])
    w.writeheader()
    w.writerows(rows)
    sys.stderr.write(f"{len(rows)} listings written.\n")


if __name__ == "__main__":
    main()
