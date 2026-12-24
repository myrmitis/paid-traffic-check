"""Black-box checks using synthetic totals only: python3 -m unittest -v."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HEADER = (ROOT / "demo/campaign.csv").read_text().splitlines()[0]
ROW = "2026-01-01,100,3,3,0,100,0,0,0"


class CheckCLI(unittest.TestCase):
    def run_file(self, path):
        return subprocess.run([sys.executable, str(ROOT / "check.py"), str(path)],
                              text=True, capture_output=True, timeout=5)

    def check_rows(self, *rows, ok=True, header=HEADER):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "confidential-path.csv"
            path.write_text("\n".join([header, *rows]) + "\n", encoding="utf-8-sig")
            result = self.run_file(path)
            if ok:
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout
            self.assertEqual(result.returncode, 2)
            self.assertFalse(result.stdout)
            self.assertNotIn("confidential", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_worked_case(self):
        result = self.run_file(ROOT / "demo/campaign.csv")
        for line in ("-90.00 USD", "1.50x outside", "85.00 USD (rounded down)", "8 total", "Credits differ"):
            self.assertIn(line, result.stdout)

    def test_internal_cash_not_customer_sales(self):
        output = self.run_file(ROOT / "demo/internal.csv").stdout
        for line in ("1.50x all | 1.25x outside", "-40.00 USD", "Outside: 5", "72.00 USD"):
            self.assertIn(line, output)

    def test_excluded_costs_retained(self):
        out = self.check_rows("2026-01-02,0,1,1,1,120,120,4,6")
        self.assertIn("-10.00 USD", out)
        self.assertIn("No outside orders", out)
        self.assertIn("n/a", out)
        self.assertNotIn("Break-even", out)

    def test_dates_and_header(self):
        for rows in [[], [ROW, ROW], [ROW, ROW.replace("01-01", "01-03")], [ROW.replace("01-01", "02-29")]]:
            self.check_rows(*rows, ok=False)
        self.check_rows(ROW, header="confidential", ok=False)
        out = self.check_rows(ROW.replace("01-01", "01-02"), ROW)
        self.assertIn("2026-01-01 to 2026-01-02", out)

    def test_bad_fields(self):
        for bad in ["confidential", "", "-1", "NaN", "1e3", "1.233", "1,200", "1000000000", '"unterminated']:
            with self.subTest(bad=bad):
                self.check_rows(ROW.replace("100", bad, 1), ok=False)
        for suffix in ["1.2,0,100,0,0,0", "1,2,100,0,0,0", "1,1,100,50,0,0",
                       "1,0,100,10,0,0", "0,0,10,0,0,0", "1,1,100,120,0,0"]:
            self.check_rows("2026-01-01,5,1," + suffix, ok=False)

    def test_exact_cents_and_fractional_credits(self):
        out = self.check_rows(ROW)
        self.assertIn("33.33 USD (rounded down)", out)
        self.assertIn("3 total", out)
        self.assertIn("0.00 USD", out)
        self.assertNotIn("Credits differ", out)
        out = self.check_rows("2026-01-01,0.23,1.25,7,0,0.01,0,0,0")
        self.assertIn("161 total", out)
        self.assertIn("Reported conversions: 1.25", out)

    def test_nonpositive_and_missing_file(self):
        out = self.check_rows("2026-01-01,50,3,3,0,80,0,10,75")
        self.assertIn("No positive contribution", out)
        self.assertNotIn("Break-even", out)
        error = self.run_file(ROOT / "missing-confidential-file.csv")
        self.assertEqual(error.returncode, 2)
        self.assertNotIn("confidential", error.stderr)
