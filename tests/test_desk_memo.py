"""The worked memo must explain the existing synthetic desk evidence, not replace it."""

import unittest

import pandas as pd

from examples.practice_data import practice_frame
from student_edition import desk_practicum as desk


class DeskMemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trials, cls.weeks, cls.later = desk.strategy_drill(practice_frame(136))
        cls.tickets = desk.execution_drill()

    def test_memo_reconciles_a_search_week_trade_and_later_account(self):
        tables = (self.trials, self.weeks, self.later, self.tickets)
        before = [frame.copy(deep=True) for frame in tables]
        memo = desk.render_memo(*tables)
        for original, unchanged in zip(tables, before, strict=True):
            pd.testing.assert_frame_equal(original, unchanged)
        self.assertIn(f"{desk.PROVIDER} ({desk.SCENARIO})", memo)
        for name in ("trials", "development_weeks", "later_ledger", "tickets"):
            self.assertIn(f"[{name}.csv]({name}.csv)", memo)
        for lab in self.trials.Lab:
            self.assertIn(f"Lab {lab}", memo)
        chosen = self.trials.loc[self.trials.Selected].iloc[0]
        self.assertIn(f"Selected Lab {chosen.Lab}", memo)
        self.assertIn(f"{chosen['Raw p']:.3f}", memo)
        self.assertIn(f"{chosen['Holm p']:.3f}", memo)
        self.assertIn(str(chosen["First trade"]), memo)
        self.assertIn(str(chosen["Last trade"]), memo)
        week = self.weeks.loc[self.weeks.Lab.eq(chosen.Lab)].iloc[0]
        for value in (
            week["Week start"],
            week["Week end"],
            f"{week['Active bp']:.3f} bp",
        ):
            self.assertIn(str(value), memo)
        trade = self.later.loc[self.later.Shares.gt(0)].iloc[0]
        for value in (
            trade["Signal date"],
            trade["Trade date"],
            f"Allocation {trade.Allocation:.3f}",
            f"Requested {trade.Requested}",
            f"Shares {trade.Shares}",
            f"${trade['Costs USD']:,.2f}",
            f"${trade['Net USD']:,.2f}",
            f"${trade['Equity USD']:,.2f}",
        ):
            self.assertIn(str(value), memo)
        last = self.later.iloc[-1]
        for value in (
            f"${last['Equity USD']:,.2f}",
            f"${last['Daily entry USD']:,.2f}",
            f"${last['Cash USD']:,.2f}",
            f"{last['Equity USD'] - last['Cash USD']:+,.2f} USD",
            f"{last['Equity USD'] - last['Daily entry USD']:+,.2f} USD",
        ):
            self.assertIn(value, memo)
        for case in self.tickets.loc[self.tickets.Control.eq("HALT"), "Case"]:
            self.assertIn(case, memo)
        self.assertIn("collect new evidence; no live-trading approval", memo)
        self.assertIn("independent weekly signs", memo)
        self.assertIn("not a sealed market holdout", memo)

        changed = self.later.copy()
        changed.loc[changed.index[-1], "Equity USD"] += 150
        self.assertIn(
            f"${changed['Equity USD'].iloc[-1]:,.2f}",
            desk.render_memo(self.trials, self.weeks, changed, self.tickets),
        )

    def test_memo_refuses_ambiguous_or_missing_selection_evidence(self):
        for name, trials, weeks, later in (
            (
                "zero selected",
                self.trials.assign(Selected=False),
                self.weeks,
                self.later,
            ),
            (
                "multiple selected",
                self.trials.assign(Selected=True),
                self.weeks,
                self.later,
            ),
            ("empty later", self.trials, self.weeks, self.later.iloc[:0]),
            ("wrong later lab", self.trials, self.weeks, self.later.assign(Lab=999)),
            ("no selected week", self.trials, self.weeks.iloc[:0], self.later),
        ):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "memo"):
                desk.render_memo(trials, weeks, later, self.tickets)

    def test_no_fill_and_cash_only_memo_never_claims_a_trade(self):
        idle = self.later.iloc[:1].copy()
        missed = idle.assign(Requested=3)
        memo = desk.render_memo(self.trials, self.weeks, missed, self.tickets.iloc[:0])
        self.assertIn("Unfilled request", memo)
        self.assertIn("Requested 3", memo)
        self.assertIn("No operational HALTs", memo)
        self.assertNotIn("Filled order", memo)
        memo = desk.render_memo(self.trials, self.weeks, idle, self.tickets)
        self.assertIn("Idle cash row", memo)
        self.assertNotIn("Filled order", memo)
