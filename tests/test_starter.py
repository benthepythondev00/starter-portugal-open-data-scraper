import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

import fetch_portugal_open_data  # noqa: E402

SAMPLE_ROWS = [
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
    },
    {
        "dataset_id": "687055108c1cd0da86631c7a",
        "title": "Transporte de passageiros (pkm) pelas empresas nacionais de transporte aéreo",
        "description": "Transporte de passageiros (pkm) pelas empresas nacionais de transporte aéreo; Anual - INE, Inquérito às Empresas de transporte aéreo https://www.ine.pt/xurl/indx/0009809",
        "organization": "Instituto Nacional de Estatística",
        "tags": ["aereo", "ine", "passageiros", "transporte", "transportes-aereos", "transportes-e-comunicacoes", "www-ine-pt"],
        "license": "cc-by",
        "created_at": "2026-02-11T10:19:48.453000+00:00",
        "last_modified": "2026-03-27T00:00:00+00:00",
        "page_url": "https://dados.gov.pt/datasets/transporte-de-passageiros-pkm-pelas-empresas-nacionais-de-transporte-aereo",
        "source": "dados.gov.pt",
        "scraped_at": "2026-12-16T11:17:26.220394+00:00",
    },
    {
        "dataset_id": "68704f198c1cd0da866318c7",
        "title": "Transporte de carga (tkm) pelas empresas nacionais de transporte aéreo",
        "description": "Transporte de carga (tkm) pelas empresas nacionais de transporte aéreo; Anual - INE, Inquérito às Empresas de transporte aéreo https://www.ine.pt/xurl/indx/0009810",
        "organization": "Instituto Nacional de Estatística",
        "tags": ["aereo", "carga", "ine", "transporte", "transportes-aereos", "transportes-e-comunicacoes", "www-ine-pt"],
        "license": "cc-by",
        "created_at": "2026-02-11T10:19:48.453000+00:00",
        "last_modified": "2026-03-27T00:00:00+00:00",
        "page_url": "https://dados.gov.pt/datasets/transporte-de-carga-tkm-pelas-empresas-nacionais-de-transporte-aereo",
        "source": "dados.gov.pt",
        "scraped_at": "2026-12-16T11:17:26.220394+00:00",
    },
]


class PortugalOpenDataStarterTests(unittest.TestCase):
    def test_build_input_defaults_and_clamps(self) -> None:
        payload = fetch_portugal_open_data.build_input()
        self.assertEqual(payload["query"], "transport")
        self.assertEqual(payload["maxResults"], 10)

        payload = fetch_portugal_open_data.build_input(query="  energia   solar ", max_results=5000)
        self.assertEqual(payload["query"], "energia solar")
        self.assertEqual(payload["maxResults"], 1000)

        payload = fetch_portugal_open_data.build_input(query="ambiente", max_results=0)
        self.assertEqual(payload["maxResults"], 1)

    def test_build_input_validates(self) -> None:
        with self.assertRaises(ValueError):
            fetch_portugal_open_data.build_input(query="")
        with self.assertRaises(ValueError):
            fetch_portugal_open_data.build_input(query="   ")
        with self.assertRaises(ValueError):
            fetch_portugal_open_data.build_input(query="x" * 201)

    def test_estimate_cap_and_run_url(self) -> None:
        payload = fetch_portugal_open_data.build_input(max_results=10)
        self.assertAlmostEqual(fetch_portugal_open_data.estimate_cap(payload), 0.02005, places=6)
        one = fetch_portugal_open_data.build_input(max_results=3)
        self.assertAlmostEqual(fetch_portugal_open_data.estimate_cap(one, memory_mb=2048), 0.0061, places=6)
        url = fetch_portugal_open_data.build_run_url(max_charge_usd=0.00605, memory_mb=512)
        self.assertIn("/acts/benthepythondev~portugal-open-data-scraper/run-sync-get-dataset-items?", url)
        self.assertIn("maxTotalChargeUsd=0.00605", url)
        self.assertIn("memory=512", url)

    def test_normalize_rows_adds_catalog_fields(self) -> None:
        rows = fetch_portugal_open_data.normalize_rows(SAMPLE_ROWS)
        self.assertEqual(rows[0]["tag_count"], 7)
        self.assertEqual(rows[0]["tags_text"], "aereo; correio; ine; transporte; transportes-aereos; transportes-e-comunicacoes; www-ine-pt")
        self.assertTrue(rows[0]["license_listed"])
        self.assertEqual(rows[0]["days_since_modified"], 638)
        self.assertEqual(rows[1]["days_since_modified"], 264)
        self.assertEqual(rows[0]["records_returned"], 3)
        self.assertEqual(rows[0]["organizations_returned"], 1)
        self.assertEqual(rows[0]["licensed_records"], 3)
        self.assertEqual(rows[0]["latest_modified"], "2026-03-27T00:00:00+00:00")
        self.assertEqual(rows[0]["organization"], "Instituto Nacional de Estatística")

    def test_derived_fields_handle_missing_values(self) -> None:
        rows = fetch_portugal_open_data.normalize_rows([{
            "dataset_id": "x", "organization": "", "tags": None, "license": None, "last_modified": None,
        }])
        self.assertEqual(rows[0]["tag_count"], 0)
        self.assertEqual(rows[0]["tags_text"], "")
        self.assertFalse(rows[0]["license_listed"])
        self.assertIsNone(rows[0]["days_since_modified"])
        self.assertEqual(rows[0]["records_returned"], 1)
        self.assertEqual(rows[0]["organizations_returned"], 0)
        self.assertEqual(rows[0]["licensed_records"], 0)
        self.assertIsNone(rows[0]["latest_modified"])
        self.assertEqual(fetch_portugal_open_data.normalize_rows([]), [])

    def test_csv_output_keeps_all_columns(self) -> None:
        rows = fetch_portugal_open_data.normalize_rows(SAMPLE_ROWS)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "catalog.csv"
            fetch_portugal_open_data.write_csv(rows, str(path))
            with path.open(encoding="utf-8") as handle:
                out = list(csv.DictReader(handle))
        self.assertEqual(len(out), 3)
        self.assertEqual(out[0]["dataset_id"], "6870547c8c1cd0da86631c25")
        self.assertEqual(out[0]["tag_count"], "7")
        self.assertEqual(out[0]["license_listed"], "True")
        self.assertEqual(out[1]["days_since_modified"], "264")
        self.assertEqual(out[0]["latest_modified"], "2026-03-27T00:00:00+00:00")

    def test_python_cli_dry_run(self) -> None:
        result = subprocess.run(
            [sys.executable, "python/fetch_portugal_open_data.py", "--query", "transport", "--max-results", "3", "--dry-run"],
            cwd=ROOT, text=True, capture_output=True, check=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["input"]["query"], "transport")
        self.assertEqual(payload["input"]["maxResults"], 3)
        self.assertAlmostEqual(payload["max_total_charge_usd"], 0.00605, places=6)
        self.assertIn("memory=512", payload["url"])

    def test_node_cli_dry_run(self) -> None:
        result = subprocess.run(
            ["node", "node/fetch_portugal_open_data.mjs", "--query", "transport", "--max-results", "3", "--dry-run"],
            cwd=ROOT, text=True, capture_output=True, check=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["input"]["query"], "transport")
        self.assertEqual(payload["input"]["maxResults"], 3)
        self.assertAlmostEqual(payload["max_total_charge_usd"], 0.00605, places=6)
        self.assertIn("memory=512", payload["url"])

    def test_python_and_node_dry_run_agree(self) -> None:
        py = subprocess.run(
            [sys.executable, "python/fetch_portugal_open_data.py", "--query", "energia", "--max-results", "25", "--dry-run"],
            cwd=ROOT, text=True, capture_output=True, check=True,
        )
        node = subprocess.run(
            ["node", "node/fetch_portugal_open_data.mjs", "--query", "energia", "--max-results", "25", "--dry-run"],
            cwd=ROOT, text=True, capture_output=True, check=True,
        )
        self.assertEqual(json.loads(py.stdout), json.loads(node.stdout))


if __name__ == "__main__":
    unittest.main()
