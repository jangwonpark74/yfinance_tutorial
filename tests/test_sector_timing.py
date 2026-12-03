"""Execution timing changes outcomes, not the original forecasts or targets."""

import unittest

import numpy as np
import pandas as pd
from ml_research import METHODS, dataset, experiment, fee_audit
from sector_replay import load_panel
from sector_timing import compare, shifted_windows


class SectorTiming(unittest.TestCase):
    def test_both_ends_move_and_no_missing_exit_is_skipped(self):
        prices = pd.DataFrame({"A": [100.0, 105.0, 120.0, 84.0, 126.0]})
        clock = pd.DataFrame({"Entry": [0, 2]}, index=[2, 4])
        moves, dates = shifted_windows(clock.iloc[:1], prices, 1)
        self.assertAlmostEqual(moves.iloc[0, 0], -0.2)
        self.assertEqual(dates["Executed entry"].tolist(), [1])
        self.assertEqual(dates["Executed exit"].tolist(), [3])
        self.assertEqual(dates["Holding sessions"].tolist(), [2])
        with self.assertRaisesRegex(ValueError, "all shifted exit marks"):
            shifted_windows(clock, prices, 1)

    def test_saved_zero_delay_and_matched_benchmark(self):
        panel, _ = load_panel()
        prices = panel.pivot(index="Date", columns="Ticker", values="Adj Close")
        predictions = experiment(dataset(panel))["predictions"]
        original = predictions.copy(deep=True)
        summary, ledger = compare(predictions, prices)
        pd.testing.assert_frame_equal(predictions, original, check_exact=True)
        self.assertTrue(summary.Weeks.eq(51).all())

        base = fee_audit(predictions).set_index(["Fee bp per traded dollar", "Method"])
        zero = summary.loc[summary["Extra sessions"].eq(0)].set_index(
            ["Fee bp", "Method"]
        )
        np.testing.assert_allclose(
            zero["Net return %"],
            base.loc[zero.index, "Net return %"],
            rtol=0,
            atol=1e-12,
        )

        results = summary.loc[summary["Fee bp"].eq(5)].pivot(
            index="Extra sessions", columns="Method", values="Net return %"
        )
        winners = (results.Stumps > results.Ridge).tolist()
        self.assertEqual(winners, [True, False, True])
        np.testing.assert_allclose(
            results["Equal weight"], [13.494, 14.098, 12.981], atol=0.001
        )
        np.testing.assert_allclose(results.Ridge, [18.377, 21.919, 18.154], atol=0.001)
        np.testing.assert_allclose(results.Stumps, [19.314, 20.736, 22.454], atol=0.001)

        for (delay, fee), group in ledger.groupby(["Extra sessions", "Fee bp"]):
            unique = group.drop_duplicates(["Executed entry", "Executed exit"])
            self.assertEqual(len(unique), 51)
            self.assertEqual(set(group.Method), set(METHODS))
            self.assertTrue(group.groupby("Original exit").Method.nunique().eq(5).all())
            self.assertEqual(unique["Executed entry"].iloc[0], f"2025-01-0{6 + delay}")
            self.assertEqual(unique["Executed exit"].iloc[-1], f"2025-12-{29 + delay}")
            self.assertEqual(
                unique["Executed entry"].iloc[1:].tolist(),
                unique["Executed exit"].iloc[:-1].tolist(),
            )
            scored = summary.loc[
                summary["Extra sessions"].eq(delay) & summary["Fee bp"].eq(fee)
            ].set_index("Method")
            np.testing.assert_allclose(
                scored["Excess vs matched equal weight pp"],
                scored["Net return %"] - scored.at["Equal weight", "Net return %"],
            )
