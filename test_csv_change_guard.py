import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


class CliTests(unittest.TestCase):
    def run_cli(self, first, second):
        with tempfile.TemporaryDirectory() as tmp:
            old, new = Path(tmp) / "old.csv", Path(tmp) / "new.csv"
            old.write_text(first, encoding="utf-8")
            new.write_text(second, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "csv_change_guard.py"), old, new, "--key", "sku"],
                capture_output=True, text=True, check=False,
            )
        return result.returncode, json.loads(result.stdout)

    def test_sample(self):
        old, new = [ROOT / "examples" / name for name in ("baseline.csv", "candidate.csv")]
        code, report = self.run_cli(old.read_text(), new.read_text())
        self.assertEqual(code, 1)
        self.assertEqual(report, {
            "status": "regression",
            "missing_columns": ["warehouse"],
            "missing_rows": ["VSE-303"],
            "erased_cells": [{"id": "BWL-202", "column": "price"}],
        })

    def test_add_reorder_edit_and_bom_allowed(self):
        code, report = self.run_cli(
            "\ufeffsku,price,notes\nA,12,\nB,13,\n",
            'price,notes,sku,new\n14,"line one\nline two",B,x\n12,,A,y\n15,,C,z\n',
        )
        self.assertEqual(code, 0)
        self.assertEqual(report["status"], "ok")

    def test_whitespace_erasure(self):
        code, report = self.run_cli("sku,price\nA,0\n", "sku,price\nA,   \n")
        self.assertEqual(code, 1)
        self.assertEqual(report["erased_cells"], [{"id": "A", "column": "price"}])

    def test_invalid_inputs(self):
        for payload, diagnostic in (
            ("sku,price\nA,2\nA,4\n", "duplicate row ID"),
            ("sku,price\n ,2\n", "blank row ID"),
            ("sku,price\nA\n", "row width"),
            ("sku,price\nA,1,extra\n", "row width"),
            ('sku,price\nA,"2\n', "unexpected end"),
            ("sku,sku\nA,B\n", "duplicate column"),
            ("code,price\nA,2\n", "key column not found"),
            ("", "missing or blank"),
        ):
            with self.subTest(payload=payload):
                code, report = self.run_cli("sku,price\nA,2\n", payload)
                self.assertEqual(code, 2)
                self.assertEqual(report["source"], "candidate")
                self.assertIn(diagnostic, report["error"])


if __name__ == "__main__":
    unittest.main()
