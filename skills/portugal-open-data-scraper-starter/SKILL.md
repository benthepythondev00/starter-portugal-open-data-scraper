---
name: portugal-open-data-scraper-starter
description: Search Portugal's national open-data catalog on dados.gov.pt with the Portugal Open Data Scraper Apify Actor. Returns one structured row per dataset with dataset ID, title, description, publishing organization, tags, license, created and last modified dates, page URL and source, plus starter catalogue fields (tag_count, tags_text, license_listed, days_since_modified, records_returned, organizations_returned, licensed_records, latest_modified). Use for Portugal dataset discovery, open-data catalog exports, CSV downloads, dashboards and research feeds. No dados.gov.pt key needed.
---

# Portugal Open Data Scraper Starter

## What this skill does

This skill runs the public [Portugal Open Data Scraper - Government Datasets Apify Actor](https://apify.com/benthepythondev/portugal-open-data-scraper) and returns one structured row per dataset in Portugal's national open-data catalog. Each row carries the dataset identifier, title, description, publishing organization, tags, license, created and last modified timestamps, the canonical dataset URL on dados.gov.pt, the source name and the scrape timestamp. The starter adds `tag_count`, `tags_text`, `license_listed`, `days_since_modified`, `records_returned`, `organizations_returned`, `licensed_records` and `latest_modified` so a catalogue search can be used without re-processing. No dados.gov.pt key, login or browser is needed; only a free Apify token.

Use it when a task asks for Portugal open data datasets, dataset metadata from dados.gov.pt, a CSV or JSON export of Portuguese government datasets, or a scheduled open-data catalogue scan. Do not use it for Portugal public tender contracts (Portal BASE), real-estate listings or statistics values inside a dataset resource; those are separate sources.

## Setup

1. Get an Apify API token from [Apify Console](https://console.apify.com/settings/integrations) and export it as `APIFY_TOKEN`.
2. Run the bundled starter from this repository:

```bash
python3 python/fetch_portugal_open_data.py --query transport --max-results 10 --csv catalog.csv
```

3. Or call the Actor directly:

```bash
curl -sS -X POST "https://api.apify.com/v2/acts/benthepythondev~portugal-open-data-scraper/run-sync-get-dataset-items?maxTotalChargeUsd=0.00605&memory=512" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"transport","maxResults":3}'
```

## Inputs

| Field | Type | Notes |
| --- | --- | --- |
| `query` | string | Dataset or topic keywords, 1 to 200 characters (default `transport`) |
| `maxResults` | integer | 1 to 1000 records (default 10 in the starter, 3 in the Actor) |

## Output fields

| Field | Meaning |
| --- | --- |
| `dataset_id`, `title`, `description`, `organization` | Dataset identity, text and publishing body |
| `tags`, `license`, `created_at`, `last_modified` | Source metadata and license string |
| `page_url`, `source`, `scraped_at` | Canonical dataset page, `dados.gov.pt` and scrape timestamp |
| `tag_count`, `tags_text` | Tag count and semicolon-joined tags for spreadsheets |
| `license_listed` | True when a non-empty license value is present |
| `days_since_modified` | Whole days between `last_modified` and `scraped_at`, or null |
| `records_returned`, `organizations_returned`, `licensed_records`, `latest_modified` | Catalogue summary across the run |

The source returns records for the requested query; check the license on `page_url` before redistribution. If a run returns no rows, broaden the query or check the spelling on [dados.gov.pt](https://dados.gov.pt/en/).

## Cost rule

The Free Apify plan charges $0.002 per result ($2.00 per 1,000 results) plus a $0.00005 Actor Start event. Higher plans pay from $0.0014 per result. Pass `maxTotalChargeUsd` (the starter computes the worst case from `maxResults`), inspect the request with `--dry-run` before spending, and use `memory=512` so the start event is charged once.

## Files

- `python/fetch_portugal_open_data.py` and `node/fetch_portugal_open_data.mjs`: zero-dependency CLIs with `--dry-run`, `--output` and `--csv`
- `examples/sample-input.json` and `examples/sample-output.json`: real input and output from public run `CfZC1afUbyRFOeJXH`
- `docs/starter-research.md`: live pricing, adjacent listings and source notes
- `llms.txt`: compact repository map
