"""Checks a learner can repeat: a frozen search, a cash ledger and a broken statement."""

import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from examples.lab_ids import new_id
from examples.practice_data import practice_frame
from student_edition import desk_practicum as desk


class DeskPracticum(unittest.TestCase):
    def test_block_signs_and_holm_keep_the_entire_search_family(self):
        self.assertEqual(desk.sign_p(4, 0), 1 / 16)
        self.assertEqual(desk.sign_p(0, 0), 1)  # every block tied: no evidence
        raw = pd.Series([0.4, 0.016, 0.021], index=[new_id(n) for n in (136, 137, 138)])
        self.assertEqual(
            desk.holm(raw).round(3).to_dict(),
            {new_id(136): 0.4, new_id(137): 0.048, new_id(138): 0.048},
        )

    def test_later_prices_cannot_select_the_rule_and_later_account_restarts(self):
        frame = practice_frame(162)
        trials, weeks, later = desk.strategy_drill(frame)
        changed = frame.copy()
        # On the last date change the opening price, inside the same bar's valid range.
        changed.loc[changed.index[-1], "Open"] = changed.Low.iloc[-1]
        other_trials, other_weeks, other_later = desk.strategy_drill(changed)
        pd.testing.assert_frame_equal(trials, other_trials)
        pd.testing.assert_frame_equal(weeks, other_weeks)
        edge = 10_000 * (
            weeks["Rule end USD"] / weeks["Rule start USD"]
            - weeks["Daily end USD"] / weeks["Daily start USD"]
        )
        self.assertTrue(edge.sub(weeks["Active bp"]).abs().lt(1e-8).all())
        for number, rows in weeks.groupby("Lab"):
            self.assertEqual(len(rows), 25)
            self.assertAlmostEqual(
                rows["Active bp"].to_numpy().mean(),
                trials.set_index("Lab").at[number, "Mean active bp/week"],
            )
        self.assertNotEqual(
            later["Daily entry USD"].iloc[-1], other_later["Daily entry USD"].iloc[-1]
        )
        self.assertEqual(set(trials.Lab), {new_id(n) for n in (136, 137, 138)})
        self.assertTrue(((trials.Wins + trials.Losses + trials.Ties) == 25).all())
        (winner,) = trials.loc[trials.Selected, "Lab"]
        self.assertEqual(set(later.Lab), {winner})
        self.assertLess(trials["Last trade"].max(), later["Signal date"].min())
        self.assertTrue((later["Signal date"] < later["Trade date"]).all())
        self.assertEqual(later["Cash USD"].unique().tolist(), [10_000])
        self.assertAlmostEqual(
            later["Equity USD"].iloc[-1], 10_000 + later["Net USD"].sum()
        )

    def test_a_missing_classroom_session_cannot_silently_shorten_either_period(self):
        frame = practice_frame(162)
        for date in ("2025-02-04", "2025-07-03"):
            with (
                self.subTest(date=date),
                self.assertRaisesRegex(ValueError, "classroom calendar"),
            ):
                desk.strategy_drill(frame[frame.Date != date])

    def test_partial_fill_size_stress_and_unfilled_intent_reconcile(self):
        tickets = desk.execution_drill().set_index("Case")
        base = tickets.loc["Partial fill"]
        self.assertEqual((base["Submitted"], base["Filled"]), (100, 60))
        self.assertAlmostEqual(base["Execution USD"], 6)
        self.assertAlmostEqual(base["Fees USD"], 0.60)
        self.assertAlmostEqual(base["Missed USD"], 40)
        self.assertAlmostEqual(base["Shortfall bp"], 46.6)
        large = tickets.loc["Double intent"]
        self.assertEqual(
            (large["Intent"], large["Submitted"], large["Filled"]), (200, 100, 60)
        )
        self.assertAlmostEqual(large["Shortfall bp"], 73.3)
        gap = tickets.loc["Above limit"]
        self.assertEqual(
            (gap["Filled"], gap["Execution USD"], gap["Fees USD"]), (0, 0, 0)
        )
        self.assertGreater(gap["Missed USD"], 0)
        self.assertEqual(
            (tickets["Ideal P/L USD"] - tickets["Marked P/L USD"]).round(2).to_dict(),
            tickets["Shortfall USD"].to_dict(),
        )
        self.assertLess(tickets.loc["Falling mark", "Missed USD"], 0)

    def test_an_account_break_is_not_market_slippage(self):
        tickets = desk.execution_drill().set_index("Case")
        base, broken = tickets.loc["Partial fill"], tickets.loc["Position break"]
        self.assertEqual(broken["Shortfall USD"], base["Shortfall USD"])
        self.assertEqual(
            (base["Control"], broken["Control"], broken["Share difference"]),
            ("MATCH", "HALT", 1),
        )
        self.assertEqual(tickets.loc["Cash break", "Control"], "HALT")
        self.assertAlmostEqual(tickets.loc["Cash break", "Cash difference USD"], -0.01)
