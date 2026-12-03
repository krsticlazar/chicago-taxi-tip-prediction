"""Check audit arithmetic and notebook output filtering with synthetic data."""

import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from audit_data import NUMERIC, TEXT, TIMESTAMPS, audit


class Phase2Checks(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)

    def test_synthetic_audit(self):
        path = self.directory / "audit.csv"
        fields = (*TIMESTAMPS, *NUMERIC, *TEXT)
        defaults = {
            "Payment Type": "Credit Card", "Taxi ID": "PRIVATE_TAXI", "Company": "PRIVATE_COMPANY",
            "Fare": "1.00", "Tips": "0.10", "Tolls": "0", "Extras": "0", "Trip Total": "1.10",
        }
        with path.open("w", encoding="utf-8", newline="") as source:
            writer = csv.DictWriter(source, fields)
            writer.writeheader()
            writer.writerows([
                defaults | {TIMESTAMPS[0]: "01/01/2024 12:00:00 AM", "Trip Total": "1.11"},
                defaults | {TIMESTAMPS[0]: "2024-01-01 10:00:00", "Trip Total": "1.12"},
                *[defaults | {TIMESTAMPS[0]: "2024-01-01 11:00:00"}] * 5,
                defaults | {TIMESTAMPS[0]: "2024-01-03 10:00:00", "Tips": "0", "Trip Total": "1"},
                defaults | {TIMESTAMPS[0]: "2024-01-03 11:00:00"},
                defaults | {TIMESTAMPS[0]: "2024-01-04 10:00:00", "Fare": "", "Tips": "", "Trip Total": ""},
                defaults | {"Tips": "", "Taxi ID": ""},
                defaults | {TIMESTAMPS[0]: "PRIVATE_TIMESTAMP", "Tips": "PRIVATE_TIP"},
                defaults | {
                    "Payment Type": "PRIVATE_PAYMENT", "Tips": "0", "Trip Total": "1",
                    "Pickup Census Tract": "98765432101",
                },
            ])

        result = audit(path)
        self.assertEqual(result["row_count"], 13)
        self.assertEqual(len(result["columns"]), 23)
        self.assertEqual(result["columns"]["Taxi ID"], {"null_count": 1, "distinct_count": 1, "kind": "text"})
        starts = result["columns"][TIMESTAMPS[0]]
        self.assertEqual(starts["min_local"], "2024-01-01T00:00:00")
        self.assertEqual(starts["max_local"], "2024-01-04T10:00:00")
        self.assertEqual(starts["nonblank_rows_by_parse_format"], {
            "%m/%d/%Y %I:%M:%S %p": 1, "%Y-%m-%d %H:%M:%S": 9, "unparsed": 1,
        })
        self.assertEqual(result["blank_money_fields"], {"none": 11, "Fare + Tips + Trip Total": 1, "Tips": 1})
        self.assertEqual(result["trip_total_check"], {"comparable_rows": 10, "off_by_more_than_one_cent": 1})
        self.assertEqual(result["card_quality"], {
            "missing_start": 1, "unparsed_start": 1, "missing_tips": 2, "unparsed_tips": 1, "missing_taxi_id": 1,
        })
        self.assertEqual(result["card_time_split"], {
            "cutoff_local": "2024-01-02T00:00:00", "before": 7, "at_or_after": 3,
            "known_target_before": 7, "known_target_at_or_after": 2,
        })
        payment = result["payments"]["Credit Card"]
        self.assertEqual(payment["nonmissing_tips"], 10)
        self.assertEqual(payment["zero_tips"], 1)
        self.assertEqual(payment["median_tips"], 0.1)
        self.assertAlmostEqual(payment["mean_tips"], 0.8 / 9)
        self.assertEqual(result["payments"]["other (unlisted)"]["row_count"], 1)
        self.assertNotIn("PRIVATE_", json.dumps(result))
        self.assertNotIn("98765432101", json.dumps(result))

    def test_report_prints_only_sources_and_allowed_tagged_text(self):
        path = self.directory / "report.ipynb"
        stdout = {"output_type": "stream", "name": "stdout", "text": ["allowed\u0000 stdout ≤\n"]}
        notebook = {"cells": [
            {"cell_type": "markdown", "source": ["Chicago ", "✓"]},
            {"cell_type": "code", "source": "first_source()", "outputs": [stdout | {"text": "SECRET_UNTAGGED"}]},
            {"cell_type": "code", "metadata": {"tags": "not-report"}, "outputs": [stdout | {"text": "SECRET_TAG"}]},
            {"cell_type": "code", "metadata": {"tags": "report"}, "outputs": [stdout | {"text": "SECRET_TAG"}]},
            {"cell_type": "code", "source": "second_source()", "metadata": {"tags": ["report"]}, "outputs": [
                stdout,
                {"output_type": "stream", "name": "stderr", "text": "SECRET_STDERR"},
                {"output_type": "error", "evalue": "SECRET_ERROR", "traceback": ["SECRET_TRACEBACK"]},
                {"output_type": "display_data", "data": {
                    "text/html": "SECRET_HTML", "image/png": "SECRET_IMAGE", "application/json": "SECRET_JSON",
                }},
                {"output_type": "execute_result", "data": {
                    "text/plain": "allowed\u202e result", "text/html": "SECRET_MIXED_HTML",
                }},
            ]},
        ]}
        path.write_text(json.dumps(notebook), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("notebook_report.py")), str(path)],
            env={**os.environ, "PYTHONIOENCODING": "cp1252"}, capture_output=True, check=True,
        )
        self.assertEqual(result.stdout.decode("utf-8").splitlines(), [
            "Chicago ✓", "first_source()", "second_source()", "allowed stdout ≤", "allowed result",
        ])
        self.assertEqual(result.stderr, b"")


if __name__ == "__main__":
    unittest.main()
