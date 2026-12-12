# appexchange-finder

**Find Salesforce AppExchange apps and the ISVs that publish them, by keyword, as a clean CSV.**

AppExchange is a goldmine for partner research and ISV prospecting, but it has no open public API and its pages are JavaScript rendered, so it is hard to list programmatically. `appexchange-finder` works around that: it finds listings through Google (Serper API), restricted to AppExchange listing pages, then enriches each with the **publisher** and **rating** read from the listing's metadata.

Use it to build a Marketing Cloud or Agentforce app audience, research competitors and partners, or prospect the ISVs behind the apps.

## Quick start

```bash
pip install -r requirements.txt
export SERPER_API_KEY=your_key      # free tier at https://serper.dev

python3 find_appexchange.py "marketing cloud" --pages 3 > apps.csv
python3 find_appexchange.py "agentforce" --no-enrich > apps.csv   # faster, names + links only
```

Each row: app name, publisher (best effort), rating, snippet, and the listing URL.

## How it works

- **Discovery**: `site:appexchange.salesforce.com/appxListingDetail <keyword>` through Serper, swept across result pages and deduped.
- **Enrichment**: fetches each listing and reads `og:description` for the publisher and the star rating from the page. Resilient: a listing that fails to fetch still appears with its name and URL.

## Pair it

Feed the publishers into [email-pattern-finder](https://github.com/shreyanshdadheech/email-pattern-finder) to reach the ISVs, or cross-reference with [salesforce-job-finder](https://github.com/shreyanshdadheech/salesforce-job-finder) for hiring signals.

## Notes

- Bring your own Serper key. Nothing is committed. This reads public listing data; respect Salesforce's terms.

## License

MIT
