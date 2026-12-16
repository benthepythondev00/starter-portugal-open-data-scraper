# Portugal Open Data Scraper starter: research and verification notes

Checked on 2026-12-16 against the live Apify Store API, the actor page, the dados.gov.pt API and a public actor run.

## Product facts

- Actor: `benthepythondev/portugal-open-data-scraper` (id `wrlwtOwNk8AAvnVRj`), page https://apify.com/benthepythondev/portugal-open-data-scraper
- Live title: "Portugal Open Data Scraper - Government Datasets"
- Actor stats on 2026-12-16: 130 total runs, 2 total users, 1 monthly user, 29 of 29 runs succeeded in the last 30 days (Store API and actor page)
- Public run used for sample rows: `CfZC1afUbyRFOeJXH` on 2026-12-16, dataset `4Fe2Rhr0ELDfvANIY`, build `1.0.1`, status SUCCEEDED, 3 rows for query `transport`
- Input schema: `query` (string, default `transport`), `maxResults` (integer 1 to 1000, default 3 in the Actor and the schema, 10 in the starter)
- Output: one row per dataset with `dataset_id`, `title`, `description`, `organization`, `tags`, `license`, `created_at`, `last_modified`, `page_url`, `source` (`dados.gov.pt`) and `scraped_at`

### Live pricing (pay per event, per plan)

| Event | Free | Bronze | Silver | Gold | Platinum | Diamond |
| --- | --- | --- | --- | --- | --- | --- |
| `apify-actor-start` | $0.00005 | $0.000045 | $0.0000425 | $0.00004 | $0.0000375 | $0.000035 |
| `apify-default-dataset-item` | $0.002 | $0.0018 | $0.0017 | $0.0016 | $0.0015 | $0.0014 |

The Free plan price is $2.00 per 1,000 results. The Gold plan price is $1.60 per 1,000 results. The start event is charged once per GB of memory, minimum one event; the starter pins `memory=512`.

## Adjacent and competing Store listings (Apify Store API, 2026-12-16)

The Store search for `dados.gov.pt` and `portugal open data` returns no other actor that indexes the national dados.gov.pt dataset catalog. The closest listings are open-data catalog or Portugal public-data actors:

| Actor | Developer | Price | Users (30 days) | Total users | Rating | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| https://apify.com/themineworks/socrata-open-data | themineworks | $0.005 start + $0.001 per record | 1 | 12 | No ratings yet | Socrata portals with SoQL filters, not dados.gov.pt |
| https://apify.com/merrily_beryl/pt-public-contracts-base | merrily_beryl | $0.003 per result-item | 1 | 2 | No ratings yet | Portugal public tenders from Portal BASE; 21 of 21 runs succeeded in 30 days |
| https://apify.com/fluxopronto/portugal-public-contracts | fluxopronto | $0.00005 start + $0.003 per contract-result | 1 | 1 | No ratings yet | Portugal public contracts from Portal BASE; 29 of 29 runs succeeded in 30 days |
| https://apify.com/alauddinburki/bpstat-data | alauddinburki | $0.0001 start + $0.0005 per item | 1 | 2 | No ratings yet | Banco de Portugal statistics, not the national dataset catalog |
| https://apify.com/benthepythondev/uk-data-gov-datasets-scraper | benthepythondev | $0.00005 start + $0.002 per item | 1 | 2 | No ratings yet | Same house template for the UK data.gov catalog; 29 of 29 runs succeeded in 30 days |
| https://apify.com/benthepythondev/portugal-open-data-scraper | benthepythondev | $0.002 ($2.00/1k) on Free | 1 | 2 | No ratings yet | Current actor for this starter; national dataset catalog metadata |

The Store API does not return written review text for these listings and none has a rating yet, so this research does not quote review text. The direct gap is a runnable developer starter for the dados.gov.pt dataset catalog with a spending cap, dry-run preview, CSV export and catalogue summary fields.

## Voice of the customer and market context

- dados.gov.pt is the Portuguese national open data portal and exposes a public JSON API at https://dados.gov.pt/api/1/datasets/ with a `total` count and paginated `data` rows. Source: https://dados.gov.pt/en/ and https://dados.gov.pt/api/1/datasets/
- Apify pay-per-event actors bill per start and per dataset record, so the pre-run cap matters for predictable cost; the starter answers that with `--dry-run` and a computed worst-case `maxTotalChargeUsd` cap. Source: https://docs.apify.com/platform/actors/monetize/pay-per-event
- The portal carries dataset licenses per record (`license` such as `cc-by` or empty when not listed), so the starter keeps `license`, `license_listed` and `page_url` on every row instead of dropping provenance. Source: https://dados.gov.pt/api/1/datasets/
- The Actor's input schema defaults to `query: transport` and caps `maxResults` at 1000, which matches the starter's validation and cost model. Source: https://apify.com/benthepythondev/portugal-open-data-scraper

## Why a starter for this actor

- The actor has no public runnable starter repository, while adjacent Portugal actors target public contracts or central bank statistics rather than the national dataset catalog.
- Developers searching for a dados.gov.pt API wrapper, Portugal open data dataset search or a quick catalog export want a copy-paste run with a spending cap before they commit to an Apify plan. The starter answers that with a zero-dependency Python and Node.js CLI, `--dry-run`, worst-case `maxTotalChargeUsd`, JSON output and a flat CSV export.
- The starter is MIT-licensed, links only Apify-native docs and official dados.gov.pt pages, and includes a `SKILL.md` so coding agents can discover and run it.

## What the starter adds beyond the raw Actor

| Field | Rule |
| --- | --- |
| `tag_count` | Number of non-empty tags on the dataset, or 0 when none are returned |
| `tags_text` | Tags joined with `; ` for spreadsheet and CSV use |
| `license_listed` | True when the source returns a non-empty license value |
| `days_since_modified` | Whole days between `last_modified` and `scraped_at`, or null when the date is missing or unreadable |
| `records_returned` | Number of rows in the run |
| `organizations_returned` | Number of distinct non-empty organizations in the run |
| `licensed_records` | Number of rows in the run with a listed license |
| `latest_modified` | Most recent `last_modified` value in the run, or null |

The CLI also computes a worst-case Free-plan `maxTotalChargeUsd` cap from `maxResults`, sets `memory=512` so the start event is one event, and supports JSON and flat CSV output.

## Verified commands

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 python/fetch_portugal_open_data.py --query transport --max-results 3 --dry-run
node node/fetch_portugal_open_data.mjs --query transport --max-results 3 --dry-run
```

## Sources

- https://apify.com/benthepythondev/portugal-open-data-scraper
- https://api.apify.com/v2/acts/wrlwtOwNk8AAvnVRj
- https://apify.com/themineworks/socrata-open-data
- https://apify.com/merrily_beryl/pt-public-contracts-base
- https://apify.com/fluxopronto/portugal-public-contracts
- https://apify.com/alauddinburki/bpstat-data
- https://apify.com/benthepythondev/uk-data-gov-datasets-scraper
- https://dados.gov.pt/en/
- https://dados.gov.pt/api/1/datasets/
- https://docs.apify.com/platform/actors/monetize/pay-per-event
