"""The exported evidence must cover the dates the research question promises."""

import math
import unittest

import numpy as np
import pandas as pd
from test_course import EXAMPLES, load


def panel(moves):
    prices = 100 * np.r_[1, np.cumprod(1 + np.asarray(moves))]
    return pd.DataFrame(
        {
            "Date": pd.bdate_range("2020-01-02", periods=len(prices)).astype(str),
            "SPY": prices,
        }
    )


class EvidenceScope(unittest.TestCase):
    def test_variance_models_score_the_same_unseen_observation(self):
        lab = load(EXAMPLES / "62_vol_clustering.py")
        # First 19 squared returns equal 1 in percent units, then a shock of 9.
        # Neither model sees the final outcome when forming its forecast.
        for last in (0, -0.04):
            row = lab.explore(panel([0.01] * 19 + [0.03, last])).iloc[0]
            self.assertEqual(row["Scored dates"], 1)
            for key, forecast in (("EWMA QLIKE", 1.48), ("Expanding QLIKE", 1.4)):
                self.assertAlmostEqual(
                    row[key], math.log(forecast) + (100 * last) ** 2 / forecast
                )
            self.assertAlmostEqual(
                row["Paired difference"], row["EWMA QLIKE"] - row["Expanding QLIKE"]
            )

    def test_zero_forecast_is_not_a_quiet_win_or_a_dropped_loss(self):
        lab = load(EXAMPLES / "62_vol_clustering.py")
        row = lab.explore(panel([0] * 20 + [0.1, 0])).iloc[0]
        self.assertEqual((row["Evaluation dates"], row["Scored dates"]), (2, 1))
        self.assertTrue(
            row[["EWMA QLIKE", "Expanding QLIKE", "Paired difference"]].isna().all()
        )

    def test_rank_ledger_keeps_the_first_anchor_as_new_outcomes_arrive(self):
        lab = load(EXAMPLES / "116_rank_ic.py")
        tape = panel(np.tile([0.01, -0.01], 100)).assign(B=100, C=101)
        early = lab.explore(tape.iloc[:40])
        full = lab.explore(tape)
        self.assertEqual(full["Signal date"].tolist(), tape.Date.iloc[21:-6:6].tolist())
        pd.testing.assert_frame_equal(early, full.iloc[: len(early)])

    def test_event_ledger_reconciles_to_the_reported_retained_count(self):
        lab = load(EXAMPLES / "118_event_study.py")
        tape = panel([0.0] * 60 + ([0] * 9 + [-0.01]) * 16 + [0] * 6)
        rows = lab.explore(tape)
        self.assertGreater(rows["Retained after spacing"].iloc[0], 12)
        self.assertEqual(rows.Event.tolist(), tape.Date.iloc[70:221:10].tolist())
        self.assertTrue(rows["Retained after spacing"].eq(len(rows)).all())
