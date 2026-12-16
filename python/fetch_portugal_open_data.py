#!/usr/bin/env python3
"""Zero-dependency CLI starter for the Portugal Open Data Scraper Apify Actor.

Usage:
    export APIFY_TOKEN="apify_api_..."
    python3 python/fetch_portugal_open_data.py --query transport --max-results 10
    python3 python/fetch_portugal_open_data.py --query energia --csv catalog.csv
    python3 python/fetch_portugal_open_data.py --dry-run
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ACTOR_ID = "benthepythondev~portugal-open-data-scraper"
API_BASE = "https://api.apify.com/v2"
PRODUCT_URL = "https://apify.com/benthepythondev/portugal-open-data-scraper"
TOKEN_URL = "https://console.apify.com/settings/integrations"
DEFAULT_QUERY = "transport"
START_EVENT_USD = 0.00005
RESULT_EVENT_USD = 0.002
DEFAULT_MEMORY_MB = 512

CSV_COLUMNS = [
    "dataset_id", "title", "description", "organization", "tags_text", "tag_count",
    "license", "license_listed", "created_at", "last_modified", "days_since_modified",
    "page_url", "source", "scraped_at", "records_returned", "organizations_returned",
    "licensed_records", "latest_modified",
]


def clean_query(value: Any) -> str:
    text = " ".join(str(value or "").split())
    if not text:
        raise ValueError("query must not be empty")
    if len(text) > 200:
        raise ValueError("query must be 200 characters or fewer")
    return text


def build_input(
    query: Optional[str] = DEFAULT_QUERY,
    max_results: int = 10,
) -> Dict[str, Any]:
    """Build the Actor input object, keeping only values the input schema accepts."""
    query_clean = clean_query(query)
    try:
        max_int = int(max_results)
    except (TypeError, ValueError):
        max_int = 10
    return {
        "query": query_clean,
        "maxResults": max(1, min(1000, max_int)),
    }


def estimate_cap(actor_input: Dict[str, Any], memory_mb: int = DEFAULT_MEMORY_MB) -> float:
    """Worst-case Free-plan charge: one start event plus one result per record."""
    results = max(0, int(actor_input.get("maxResults", 0) or 0))
    start_events = max(1, math.ceil(int(memory_mb) / 1024))
    return round(start_events * START_EVENT_USD + results * RESULT_EVENT_USD, 6)


def build_run_url(
    max_charge_usd: Optional[float] = None,
    timeout_secs: Optional[int] = None,
    memory_mb: Optional[int] = None,
    api_base: str = API_BASE,
) -> str:
    params: Dict[str, Any] = {}
    if max_charge_usd is not None:
        params["maxTotalChargeUsd"] = f"{float(max_charge_usd):.5f}"
    if timeout_secs is not None:
        params["timeout"] = int(timeout_secs)
    if memory_mb is not None:
        params["memory"] = int(memory_mb)
    query = f"?{urlencode(params)}" if params else ""
    return f"{api_base}/acts/{ACTOR_ID}/run-sync-get-dataset-items{query}"


def _parse_dt(value: Any) -> Optional[datetime]:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _tags_list(value: Any) -> List[str]:
    if isinstance(value, list):
        items = value
    elif isinstance(value, str):
        items = re.split(r"[,;]", value)
    else:
        items = []
    out: List[str] = []
    for item in items:
        text = str(item).strip()
        if text:
            out.append(text)
    return out


def catalog_stats(rows: List[Dict[str, Any]]) -> Dict[str, Any]:
    orgs = {
        str(row.get("organization")).strip()
        for row in rows
        if str(row.get("organization") or "").strip()
    }
    licensed = sum(1 for row in rows if str(row.get("license") or "").strip())
    latest = None
    latest_dt = None
    for row in rows:
        dt = _parse_dt(row.get("last_modified"))
        if dt is not None and (latest_dt is None or dt > latest_dt):
            latest_dt = dt
            latest = row.get("last_modified")
    return {
        "records_returned": len(rows),
        "organizations_returned": len(orgs),
        "licensed_records": licensed,
        "latest_modified": latest,
    }


def normalize_row(row: Dict[str, Any], stats: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Keep every Actor field and add catalogue fields for scanning and spreadsheets."""
    out = dict(row)
    tags = _tags_list(row.get("tags"))
    out["tag_count"] = len(tags)
    out["tags_text"] = "; ".join(tags)
    out["license_listed"] = bool(str(row.get("license") or "").strip())
    reference = _parse_dt(row.get("scraped_at")) or datetime.now(timezone.utc)
    modified = _parse_dt(row.get("last_modified"))
    out["days_since_modified"] = (reference - modified).days if modified is not None else None
    out.update(stats if stats is not None else catalog_stats([row]))
    return out


def normalize_rows(rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    stats = catalog_stats(rows)
    return [normalize_row(row, stats) for row in rows]


def flatten_row(row: Dict[str, Any]) -> Dict[str, Any]:
    flat = dict(row)
    for column in CSV_COLUMNS:
        flat.setdefault(column, None)
    return {column: flat.get(column) for column in CSV_COLUMNS}


def write_csv(rows: List[Dict[str, Any]], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow(flatten_row(row))


def fetch(
    actor_input: Dict[str, Any],
    token: str,
    max_charge_usd: Optional[float] = None,
    timeout_secs: Optional[int] = None,
    memory_mb: Optional[int] = None,
) -> List[Dict[str, Any]]:
    url = build_run_url(max_charge_usd=max_charge_usd, timeout_secs=timeout_secs, memory_mb=memory_mb)
    body = json.dumps(actor_input).encode("utf-8")
    request = Request(
        url, data=body, method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "starter-portugal-open-data-scraper/1.0",
        },
    )
    try:
        with urlopen(request, timeout=600) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"Apify API returned HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach the Apify API: {exc.reason}") from exc
    if not isinstance(payload, list):
        raise RuntimeError(f"Unexpected response from the Apify API: {str(payload)[:500]}")
    return payload


def summarize(rows: List[Dict[str, Any]]) -> str:
    if not rows:
        return "0 Portugal open-data records returned"
    stats = catalog_stats(rows)
    latest = stats["latest_modified"] or "unknown"
    return (
        f"{len(rows)} Portugal open-data dataset(s): "
        f"{stats['organizations_returned']} organization(s), "
        f"{stats['licensed_records']} licensed, latest modification {latest}"
    )


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Search Portugal's national open-data catalog with the Portugal Open Data Scraper Apify Actor.",
        epilog=f"Actor page: {PRODUCT_URL}",
    )
    parser.add_argument("--query", default=DEFAULT_QUERY, help="Dataset or topic keywords (default transport)")
    parser.add_argument("--max-results", type=int, default=10, help="Maximum records, 1-1000 (default 10)")
    parser.add_argument("--max-charge", type=float, default=None, help="Apify maxTotalChargeUsd cap; defaults to the computed worst case")
    parser.add_argument("--timeout", type=int, default=None, help="Apify run timeout in seconds")
    parser.add_argument("--memory", type=int, default=DEFAULT_MEMORY_MB, help="Apify run memory in MB (default 512)")
    parser.add_argument("--token", default=None, help="Apify token (default: APIFY_TOKEN environment variable)")
    parser.add_argument("--output", default=None, help="Write the full JSON rows to this file")
    parser.add_argument("--csv", dest="csv_path", default=None, help="Write a flat CSV to this file")
    parser.add_argument("--dry-run", action="store_true", help="Print the request without calling Apify")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    if args.memory < 128:
        print("Input error: --memory must be at least 128", file=sys.stderr)
        return 2
    try:
        payload = build_input(query=args.query, max_results=args.max_results)
    except ValueError as exc:
        print(f"Input error: {exc}", file=sys.stderr)
        return 2
    computed_cap = estimate_cap(payload, args.memory)
    cap = args.max_charge if args.max_charge is not None else computed_cap
    if cap <= 0:
        print("Input error: --max-charge must be greater than 0", file=sys.stderr)
        return 2
    url = build_run_url(max_charge_usd=cap, timeout_secs=args.timeout, memory_mb=args.memory)
    if args.dry_run:
        print(json.dumps({
            "url": url, "input": payload,
            "max_total_charge_usd": cap, "estimated_max_charge_usd": computed_cap,
        }, indent=2))
        return 0
    token = args.token or os.environ.get("APIFY_TOKEN", "")
    if not token:
        print(f"Missing APIFY_TOKEN. Get a free token at {TOKEN_URL} and export APIFY_TOKEN.", file=sys.stderr)
        return 2
    try:
        rows = fetch(payload, token, max_charge_usd=cap, timeout_secs=args.timeout, memory_mb=args.memory)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    normalized = normalize_rows(rows)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            json.dump(normalized, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
    if args.csv_path:
        write_csv(normalized, args.csv_path)
    if args.output or args.csv_path:
        print(summarize(normalized), file=sys.stderr)
        if args.output:
            print(f"JSON: {args.output}", file=sys.stderr)
        if args.csv_path:
            print(f"CSV: {args.csv_path}", file=sys.stderr)
    else:
        print(json.dumps(normalized, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
