# Portugal Open Data Scraper Starter: Python and Node.js CLI for dados.gov.pt Datasets

Run the [Portugal Open Data Scraper - Government Datasets Apify Actor](https://apify.com/benthepythondev/portugal-open-data-scraper) from a terminal with zero third-party dependencies. Search Portugal's national open-data catalog on [dados.gov.pt](https://dados.gov.pt/en/) and get one structured row per dataset: title, description, organization, tags, license, created and modified dates, and the canonical dataset URL. Python 3.9+ and Node.js 18+ clients share the same flags.

The Actor reads the public dados.gov.pt API, so no dados.gov.pt login or key is needed. This starter handles the Apify API request, input validation, worst-case spending cap, dry-run preview, JSON output and flat CSV export. You only need a free Apify API token.

Last verified: December 16, 2026.

## Quick start

1. Create a free Apify account and copy an API token from [Apify Console - API and Integrations](https://console.apify.com/settings/integrations). The Free plan includes $5 of monthly platform usage.
2. Export the token in your shell:

```bash
export APIFY_TOKEN="apify_api_..."
```

3. Search the catalog for transport datasets with Python:

```bash
python3 python/fetch_portugal_open_data.py --query transport --max-results 10
```

4. Or run the same query with Node.js 18+:

```bash
node node/fetch_portugal_open_data.mjs --query transport --max-results 10
```

Both commands print a JSON array of dataset rows. Add `--csv catalog.csv` for a spreadsheet file, or `--output catalog.json` to save the rows.

### curl equivalent

```bash
curl -sS -X POST "https://api.apify.com/v2/acts/benthepythondev~portugal-open-data-scraper/run-sync-get-dataset-items?maxTotalChargeUsd=0.00605&memory=512" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"transport","maxResults":3}'
```

## What is included

| File | Purpose |
| --- | --- |
| `python/fetch_portugal_open_data.py` | Zero-dependency Python CLI for `run-sync-get-dataset-items`, with JSON and CSV output |
| `node/fetch_portugal_open_data.mjs` | Zero-dependency Node.js 18+ ESM CLI with the same flags |
| `examples/sample-input.json` | Ready input for the transport query with 3 records |
| `examples/sample-output.json` | Three real rows from public actor run `CfZC1afUbyRFOeJXH` on December 16, 2026 (dataset `4Fe2Rhr0ELDfvANIY`), plus starter summary fields |
| `tests/test_starter.py` | Unit tests for input mapping, catalogue summary fields, CSV output and both CLIs in dry-run mode |
| `docs/starter-research.md` | Live pricing, adjacent listings and verification notes |
| `schema/input-schema.json` | Input schema copied from the actor package |
| `schema/dataset-schema.json` | Dataset view schema copied from the actor package |
| `schema/output-schema.json` | Output schema copied from the actor package |
| `schema/actor-snapshot.json` | Live actor identity and per-plan pricing snapshot |
| `skills/portugal-open-data-scraper-starter/SKILL.md` | Agent Skill for coding assistants |
| `llms.txt` | Short machine-readable map for coding agents |

## CLI options

| Option | Python | Node.js | Description |
| --- | --- | --- | --- |
| Query | `--query transport` | `--query transport` | Dataset or topic keywords, 1 to 200 characters (default: `transport`). |
| Max results | `--max-results 100` | `--max-results 100` | Maximum records per run, 1 to 1000 (default: 10). |
| Spending cap | `--max-charge 0.05` | `--max-charge 0.05` | Sent as Apify `maxTotalChargeUsd`. Default: computed worst case from `maxResults` and memory. |
| Timeout | `--timeout 120` | `--timeout 120` | Apify run timeout in seconds. |
| Memory | `--memory 512` | `--memory 512` | Apify run memory in MB (default: 512, keeps `apify-actor-start` at one event). |
| JSON file | `--output catalog.json` | `--output catalog.json` | Write full rows to a file. |
| CSV file | `--csv catalog.csv` | `--csv catalog.csv` | Write the flat catalogue table. |
| Dry run | `--dry-run` | `--dry-run` | Print the exact request, input and charge cap without calling Apify. |

Examples:

```bash
# Energy datasets saved as CSV
python3 python/fetch_portugal_open_data.py --query energia --max-results 100 --csv energia.csv

# Environment datasets with Node.js, saved to JSON
node node/fetch_portugal_open_data.mjs --query ambiente --max-results 50 --output ambiente.json

# Inspect the request and spending cap before running
python3 python/fetch_portugal_open_data.py --query transport --dry-run
```

## Output and derived fields

Every row keeps the Actor fields: `dataset_id`, `title`, `description`, `organization`, `tags`, `license`, `created_at`, `last_modified`, `page_url`, `source` and `scraped_at`.

The starter adds catalogue fields that make a search result easier to scan and load into a warehouse:

| Field | Meaning |
| --- | --- |
| `tag_count` | Number of non-empty tags on the dataset, or 0 when none are returned |
| `tags_text` | Tags joined with `; ` for spreadsheet and CSV use |
| `license_listed` | True when the source returns a non-empty license value |
| `days_since_modified` | Whole days between `last_modified` and `scraped_at`, or `null` when the date is missing or unreadable |
| `records_returned` | Number of rows in the run |
| `organizations_returned` | Number of distinct non-empty organizations in the run |
| `licensed_records` | Number of rows in the run with a listed license |
| `latest_modified` | Most recent `last_modified` value in the run, or `null` |

The CSV column order is: `dataset_id, title, description, organization, tags_text, tag_count, license, license_listed, created_at, last_modified, days_since_modified, page_url, source, scraped_at, records_returned, organizations_returned, licensed_records, latest_modified`. The CSV has one row per dataset.

## Real output

These rows came from public actor run `CfZC1afUbyRFOeJXH` on December 16, 2026 with dataset `4Fe2Rhr0ELDfvANIY`, for query `transport` with `maxResults` 3. The starter adds `tag_count`, `tags_text`, `license_listed`, `days_since_modified` and the catalogue summary:

```json
{
  "dataset_id": "6870547c8c1cd0da86631c25",
  "title": "Transporte de correio (tkm) pelas empresas nacionais de transporte aéreo",
  "description": "Transporte de correio (tkm) pelas empresas nacionais de transporte aéreo; Anual - INE, Inquérito às Empresas de transporte aéreo https://www.ine.pt/xurl/indx/0009811",
  "organization": "Instituto Nacional de Estatística",
  "tags": ["aereo", "correio", "ine", "transporte", "transportes-aereos", "transportes-e-comunicacoes", "www-ine-pt"],
  "license": "cc-by",
  "created_at": "2026-02-11T10:19:48.454000+00:00",
  "last_modified": "2025-03-18T00:00:00+00:00",
  "page_url": "https://dados.gov.pt/datasets/transporte-de-correio-tkm-pelas-empresas-nacionais-de-transporte-aereo",
  "source": "dados.gov.pt",
  "scraped_at": "2026-12-16T11:17:26.220394+00:00",
  "tag_count": 7,
  "tags_text": "aereo; correio; ine; transporte; transportes-aereos; transportes-e-comunicacoes; www-ine-pt",
  "license_listed": true,
  "days_since_modified": 638,
  "records_returned": 3,
  "organizations_returned": 1,
  "licensed_records": 3,
  "latest_modified": "2026-03-27T00:00:00+00:00"
}
```

## Pricing

On the Apify Free plan this Actor charges $0.002 per result ($2.00 per 1,000 results) plus a $0.00005 Actor Start event. Higher plans pay less per result, down to $0.0014 on Diamond. The starter computes the worst-case cap from `--max-results` (3 records = $0.00605 on Free, 10 records = $0.02005) and sends it as `maxTotalChargeUsd`, so a run cannot overspend. Use `memory=512` so the start event is charged once. The input limit controls both dataset size and result-event spend.

## Data source and license

Data comes from the national open data portal [dados.gov.pt](https://dados.gov.pt/en/) and its public API at `https://dados.gov.pt/api/1/datasets/`. This starter is MIT-licensed and is an independent client for the public Apify Actor above, not an official product of dados.gov.pt or the Portuguese public administration. Each row keeps `license`, `page_url` and `source` so downstream users can trace the dataset and its license back to the publisher. Check the license on the source page before redistribution; licenses vary by dataset.

## FAQ

### Do I need a dados.gov.pt API key?

No. The dados.gov.pt API used by the Actor is public and needs no key or login. You only need a free Apify token to run the Actor through its API.

### How do I search in Portuguese?

Pass Portuguese topic terms in `--query`, for example `--query transportes` or `--query energia`. The Actor sends the query to the dados.gov.pt dataset API. If a narrow term returns nothing, broaden the term or raise `--max-results`.

### What fields are returned for each dataset?

Each row returns the dataset identifier, title, description, publishing organization, tags, license, created and last modified timestamps, the dataset page URL, the source name `dados.gov.pt` and the scrape timestamp. The starter adds `tag_count`, `tags_text`, `license_listed`, `days_since_modified` and catalogue summary fields.

### Can I export to CSV or Excel?

Yes. Pass `--csv catalog.csv`, or open the run dataset in the Apify Console and download JSON, CSV or Excel.

### Why did my run return no rows?

The query may be too narrow or the portal may have no matching dataset. Try a broader term, check the spelling on [dados.gov.pt](https://dados.gov.pt/en/), and keep `--max-results` modest while testing.

### How is this different from calling the Actor directly?

The starter adds input validation, a computed `maxTotalChargeUsd` cap, a dry-run preview, flat CSV export, catalogue summary fields and matching Python and Node.js CLIs. It calls the same public Actor and returns the same core dataset fields.

### Is this an official dados.gov.pt product?

No. It is an independent MIT-licensed starter for the Apify Actor above. For official data questions, check the publisher page linked in `page_url`.
