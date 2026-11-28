"""Check arithmetic, timing, and the report withholding policy independently."""
import csv
import hashlib
import io
import subprocess
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path
from tempfile import TemporaryDirectory

from student_edition import fx_performance as fx


class FXPerformance(unittest.TestCase):
    def test_compound_each_krw_series_not_the_daily_active_difference(self):
        base, first, last = fx.reconcile(fx.load_quotes(fx.CASE))
        self.assertIsNone(base["portfolio_krw_return"])
        self.assertEqual(first["krw_per_usd"], D("1352"))
        self.assertEqual(first["portfolio_fx_interaction"], D(".0024"))
        self.assertEqual(first["portfolio_krw_return"], D(".1024"))
        self.assertEqual(first["benchmark_krw_return"], D(".0712"))
        self.assertEqual(last["portfolio_krw_return"], D("-.0396"))
        self.assertEqual(last["portfolio_cumulative_krw_return"], D(".05874496"))
        self.assertEqual(last["benchmark_cumulative_krw_return"], D(".06027376"))
        self.assertEqual(first["active_krw_pp"] + last["active_krw_pp"], D(".18"))
        self.assertEqual(last["cumulative_active_krw_pp"], D("-.15288"))

    def test_future_mark_not_eligible_even_if_published_before_cutoff(self):
        tape = fx.load_quotes(fx.CASE)
        when = fx.utc("2025-01-07T21:03:00Z")
        tape["krw_per_usd"][when] = fx.Quote(when, when, D(1400))
        self.assertEqual(fx.reconcile(tape)[1]["krw_per_usd"], D("1352"))

    def test_stale_quote_withholds_report_and_earlier_publication_changes_it(self):
        with TemporaryDirectory() as tmp:
            tape = Path(tmp) / "edited.csv"
            output = Path(tmp) / "report.csv"
            text = fx.CASE.read_text().replace(
                "krw_per_usd,2025-01-07T20:55:00Z,2025-01-07T20:56:00Z,1352\n", "")
            tape.write_text(text)
            args = [sys.executable, str(fx.CASE.with_name("fx_performance.py")),
                    "--input", str(tape), "--csv", str(output)]
            proc = subprocess.run(args, capture_output=True, text=True, timeout=10)
            self.assertEqual(proc.returncode, 1)
            self.assertIn("Report withheld", proc.stderr)
            self.assertFalse(output.exists())
            tape.write_text(text.replace("2025-01-07T21:30:00Z", "2025-01-07T21:04:00Z"))
            subprocess.run(args, capture_output=True, check=True, timeout=10)
            ledger = list(csv.DictReader(io.StringIO(output.read_text())))
            self.assertEqual(D(ledger[1]["portfolio_krw_return"]), D(".113"))
            self.assertEqual(ledger[1]["krw_per_usd_available_utc"], "2025-01-07T21:04:00+00:00")
            self.assertIn("Local experiment", ledger[1]["source"])
            self.assertEqual(ledger[1]["input_sha256"], hashlib.sha256(tape.read_bytes()).hexdigest())

    def test_missing_portfolio_mark_cannot_use_yesterday(self):
        tape = fx.load_quotes(fx.CASE)
        del tape["portfolio_usd"][fx.MARKS[1]]
        with self.assertRaisesRegex(ValueError, "unpublished portfolio_usd"):
            fx.reconcile(tape)

    def test_duplicate_observation_is_not_silently_used_as_a_revision(self):
        with TemporaryDirectory() as tmp:
            tape = Path(tmp) / "edited.csv"
            text = fx.CASE.read_text()
            tape.write_text(text + text.splitlines()[-1] + "\n")
            with self.assertRaisesRegex(ValueError, "duplicate observation timestamp"):
                fx.load_quotes(tape)
