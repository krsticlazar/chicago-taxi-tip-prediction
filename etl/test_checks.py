"""Exercise the ETL checks on synthetic input only."""

import csv
import tempfile
import unittest
from pathlib import Path

from fingerprint import fingerprint
from header_sample import header_sample
from profile_column import profile_column


class EtlChecks(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "synthetic.csv"

    def test_fingerprint(self):
        self.path.write_bytes(b"abc")
        self.assertEqual(fingerprint(self.path), {
            "size_bytes": 3,
            "sha256": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        })

    def test_seeded_sample_bounds(self):
        self.path.write_text("id\n" + "\n".join(map(str, range(50))), encoding="utf-8")
        sample = header_sample(self.path, 20, 42)
        self.assertEqual(sample, header_sample(self.path, 20, 42))
        self.assertEqual(sample["header"], ["id"])
        self.assertEqual(len({row[0] for row in sample["sample"]}), 20)
        self.assertEqual(header_sample(self.path, 0, 42)["sample"], [])
        with self.assertRaises(ValueError):
            header_sample(self.path, 21, 42)

    def test_profiles(self):
        self.path.write_text('Tips,Payment\n"$1,000",Credit\n0,Cash\n,Credit\nbad,Cash\n', encoding="utf-8")
        tips = profile_column(self.path, "Tips", "numeric")
        self.assertEqual(tips["row_count"], 4)
        self.assertEqual(tips["null_count"], 1)
        self.assertEqual(tips["null_share"], 0.25)
        self.assertEqual(tips["distinct_count"], 3)
        self.assertEqual(tips["numeric_parse_failures"], 1)
        self.assertEqual(tips["mean"], 500)
        self.assertEqual(tips["std"], 500)
        self.assertEqual(tips["quantiles"], {1: 10, 25: 250, 50: 500, 75: 750, 99: 990})
        self.assertEqual(tips["zero_count"], 1)
        payment = profile_column(self.path, "Payment")
        self.assertEqual(payment["numeric_parse_failures"], 4)
        self.assertEqual(payment["top_value_counts"], [("Credit", 2), ("Cash", 2)])

    def test_rejects_malformed_rows_without_showing_them(self):
        self.path.write_text("id,value\n1\n", encoding="utf-8")
        self.assertEqual(header_sample(self.path, 0, 42)["header"], ["id", "value"])
        for check in (lambda: header_sample(self.path, 5, 42), lambda: profile_column(self.path, "id")):
            with self.assertRaisesRegex(csv.Error, r"^Unexpected field count at CSV line 2\.$"):
                check()


if __name__ == "__main__":
    unittest.main()
