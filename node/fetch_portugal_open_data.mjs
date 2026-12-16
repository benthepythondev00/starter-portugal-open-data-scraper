#!/usr/bin/env node
// Zero-dependency Node.js 18+ CLI starter for the Portugal Open Data Scraper Apify Actor.
//
// Usage:
//   export APIFY_TOKEN="apify_api_..."
//   node node/fetch_portugal_open_data.mjs --query transport --max-results 10
//   node node/fetch_portugal_open_data.mjs --query energia --csv catalog.csv
//   node node/fetch_portugal_open_data.mjs --dry-run

import { writeFile } from "node:fs/promises";

const ACTOR_ID = "benthepythondev~portugal-open-data-scraper";
const API_BASE = "https://api.apify.com/v2";
const PRODUCT_URL = "https://apify.com/benthepythondev/portugal-open-data-scraper";
const TOKEN_URL = "https://console.apify.com/settings/integrations";
const DEFAULT_QUERY = "transport";
const START_EVENT_USD = 0.00005;
const RESULT_EVENT_USD = 0.002;
const DEFAULT_MEMORY_MB = 512;

export const CSV_COLUMNS = [
  "dataset_id", "title", "description", "organization", "tags_text", "tag_count",
  "license", "license_listed", "created_at", "last_modified", "days_since_modified",
  "page_url", "source", "scraped_at", "records_returned", "organizations_returned",
  "licensed_records", "latest_modified",
];

export function cleanQuery(value) {
  const text = String(value ?? "").trim().split(/\s+/).filter(Boolean).join(" ");
  if (!text) throw new Error("query must not be empty");
  if (text.length > 200) throw new Error("query must be 200 characters or fewer");
  return text;
}

export function buildInput({ query = DEFAULT_QUERY, maxResults = 10 } = {}) {
  const queryClean = cleanQuery(query);
  let maxInt = Math.trunc(Number(maxResults));
  if (!Number.isFinite(maxInt)) maxInt = 10;
  return {
    query: queryClean,
    maxResults: Math.max(1, Math.min(1000, maxInt)),
  };
}

export function estimateCap(actorInput, memoryMb = DEFAULT_MEMORY_MB) {
  const results = Math.max(0, Math.trunc(Number(actorInput.maxResults ?? 0) || 0));
  const startEvents = Math.max(1, Math.ceil(Number(memoryMb) / 1024));
  return Math.round((startEvents * START_EVENT_USD + results * RESULT_EVENT_USD) * 1e6) / 1e6;
}

export function buildRunUrl({ maxChargeUsd = null, timeoutSecs = null, memoryMb = null } = {}) {
  const params = new URLSearchParams();
  if (maxChargeUsd !== null && maxChargeUsd !== undefined) {
    params.set("maxTotalChargeUsd", Number(maxChargeUsd).toFixed(5));
  }
  if (timeoutSecs !== null && timeoutSecs !== undefined) {
    params.set("timeout", String(Math.trunc(timeoutSecs)));
  }
  if (memoryMb !== null && memoryMb !== undefined) {
    params.set("memory", String(Math.trunc(memoryMb)));
  }
  const query = params.toString();
  return `${API_BASE}/acts/${ACTOR_ID}/run-sync-get-dataset-items${query ? `?${query}` : ""}`;
}

function parseDate(value) {
  if (typeof value !== "string" || !value.trim()) return null;
  const ms = Date.parse(value.trim());
  return Number.isFinite(ms) ? new Date(ms) : null;
}

function tagsList(value) {
  let items = [];
  if (Array.isArray(value)) items = value;
  else if (typeof value === "string") items = value.split(/[,;]/);
  return items.map((item) => String(item).trim()).filter(Boolean);
}

export function catalogStats(rows = []) {
  const orgs = new Set(
    rows.map((row) => String(row?.organization ?? "").trim()).filter(Boolean),
  );
  const licensed = rows.filter((row) => String(row?.license ?? "").trim()).length;
  let latest = null;
  let latestMs = null;
  for (const row of rows) {
    const dt = parseDate(row?.last_modified);
    if (dt !== null && (latestMs === null || dt.getTime() > latestMs)) {
      latestMs = dt.getTime();
      latest = row.last_modified;
    }
  }
  return {
    records_returned: rows.length,
    organizations_returned: orgs.size,
    licensed_records: licensed,
    latest_modified: latest,
  };
}

export function normalizeRow(row, stats = null) {
  const tags = tagsList(row?.tags);
  const reference = parseDate(row?.scraped_at) ?? new Date();
  const modified = parseDate(row?.last_modified);
  return {
    ...row,
    tag_count: tags.length,
    tags_text: tags.join("; "),
    license_listed: Boolean(String(row?.license ?? "").trim()),
    days_since_modified: modified !== null
      ? Math.floor((reference.getTime() - modified.getTime()) / 86400000)
      : null,
    ...(stats ?? catalogStats([row])),
  };
}

export function normalizeRows(rows = []) {
  const stats = catalogStats(rows);
  return rows.map((row) => normalizeRow(row, stats));
}

export function flattenRow(row) {
  const flat = {};
  for (const column of CSV_COLUMNS) flat[column] = row?.[column] ?? null;
  return flat;
}

function csvCell(value) {
  if (value === null || value === undefined) return "";
  const text = String(value);
  return /[",\n\r]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

export function toCsv(rows) {
  const lines = [CSV_COLUMNS.join(",")];
  for (const row of rows) {
    const flat = flattenRow(row);
    lines.push(CSV_COLUMNS.map((column) => csvCell(flat[column])).join(","));
  }
  return `${lines.join("\n")}\n`;
}

export async function fetchRows(actorInput, token, { maxChargeUsd = null, timeoutSecs = null, memoryMb = null } = {}) {
  const url = buildRunUrl({ maxChargeUsd, timeoutSecs, memoryMb });
  const response = await fetch(url, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      "User-Agent": "starter-portugal-open-data-scraper/1.0",
    },
    body: JSON.stringify(actorInput),
  });
  if (!response.ok) {
    const detail = (await response.text()).slice(0, 500);
    throw new Error(`Apify API returned HTTP ${response.status}: ${detail}`);
  }
  const payload = await response.json();
  if (!Array.isArray(payload)) throw new Error(`Unexpected response from the Apify API: ${JSON.stringify(payload).slice(0, 500)}`);
  return payload;
}

function summarize(rows) {
  if (rows.length === 0) return "0 Portugal open-data records returned";
  const stats = catalogStats(rows);
  const latest = stats.latest_modified ?? "unknown";
  return `${rows.length} Portugal open-data dataset(s): ${stats.organizations_returned} organization(s), ${stats.licensed_records} licensed, latest modification ${latest}`;
}

function parseArgs(argv) {
  const args = {
    query: DEFAULT_QUERY, maxResults: 10,
    maxCharge: null, timeout: null, memory: DEFAULT_MEMORY_MB, token: null,
    output: null, csv: null, dryRun: false,
  };
  for (let i = 0; i < argv.length; i += 1) {
    const flag = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) throw new Error(`Missing value for ${flag}`);
      i += 1;
      return argv[i];
    };
    switch (flag) {
      case "--query": args.query = next(); break;
      case "--max-results": args.maxResults = Number(next()); break;
      case "--max-charge": args.maxCharge = Number(next()); break;
      case "--timeout": args.timeout = Number(next()); break;
      case "--memory": args.memory = Number(next()); break;
      case "--token": args.token = next(); break;
      case "--output": args.output = next(); break;
      case "--csv": args.csv = next(); break;
      case "--dry-run": args.dryRun = true; break;
      case "--help":
      case "-h": args.help = true; break;
      default: throw new Error(`Unknown option: ${flag}`);
    }
  }
  return args;
}

const HELP = `Search Portugal's national open-data catalog with the Portugal Open Data Scraper Apify Actor.

Options:
  --query <text>            Dataset or topic keywords (default transport)
  --max-results <n>         Maximum records, 1-1000 (default 10)
  --max-charge <usd>        Apify maxTotalChargeUsd cap; defaults to the computed worst case
  --timeout <secs>          Apify run timeout
  --memory <mb>             Apify memory in MB (default 512)
  --token <token>           Apify token (default APIFY_TOKEN environment variable)
  --output <file>           Write full JSON rows to a file
  --csv <file>              Write a flat CSV to a file
  --dry-run                 Print the request without calling Apify

Actor page: ${PRODUCT_URL}
`;

export async function main(argv = process.argv.slice(2)) {
  let args;
  try {
    args = parseArgs(argv);
  } catch (error) {
    console.error(`Input error: ${error.message}`);
    return 2;
  }
  if (args.help) {
    console.log(HELP);
    return 0;
  }
  if (!Number.isFinite(args.memory) || args.memory < 128) {
    console.error("Input error: --memory must be at least 128");
    return 2;
  }
  let payload;
  try {
    payload = buildInput({ query: args.query, maxResults: args.maxResults });
  } catch (error) {
    console.error(`Input error: ${error.message}`);
    return 2;
  }
  const computedCap = estimateCap(payload, args.memory);
  const cap = args.maxCharge !== null ? args.maxCharge : computedCap;
  if (!Number.isFinite(cap) || cap <= 0) {
    console.error("Input error: --max-charge must be greater than 0");
    return 2;
  }
  const url = buildRunUrl({ maxChargeUsd: cap, timeoutSecs: args.timeout, memoryMb: args.memory });
  if (args.dryRun) {
    console.log(JSON.stringify({
      url, input: payload,
      max_total_charge_usd: cap, estimated_max_charge_usd: computedCap,
    }, null, 2));
    return 0;
  }
  const token = args.token ?? process.env.APIFY_TOKEN ?? "";
  if (!token) {
    console.error(`Missing APIFY_TOKEN. Get a free token at ${TOKEN_URL} and export APIFY_TOKEN.`);
    return 2;
  }
  let rows;
  try {
    rows = await fetchRows(payload, token, {
      maxChargeUsd: cap, timeoutSecs: args.timeout, memoryMb: args.memory,
    });
  } catch (error) {
    console.error(error.message);
    return 1;
  }
  const normalized = normalizeRows(rows);
  if (args.output) {
    await writeFile(args.output, `${JSON.stringify(normalized, null, 2)}\n`, "utf8");
  }
  if (args.csv) {
    await writeFile(args.csv, toCsv(normalized), "utf8");
  }
  if (args.output || args.csv) {
    console.error(summarize(normalized));
    if (args.output) console.error(`JSON: ${args.output}`);
    if (args.csv) console.error(`CSV: ${args.csv}`);
  } else {
    console.log(JSON.stringify(normalized, null, 2));
  }
  return 0;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().then((code) => process.exit(code));
}
