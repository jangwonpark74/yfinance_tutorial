"""Counterexamples for the price → order → forecast learning path."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from test_course import EXAMPLES, load

from examples import trade_replay as tr
from examples.practice_data import practice_frame


class HoldingPeriodLabs(unittest.TestCase):
    def test_download_selects_the_named_ticker_and_keeps_both_price_bases(self):
        lesson = load(EXAMPLES / "125_execution_labels.py")
        raw = pd.DataFrame(
            [[80.0, 90.0, 100.0, 101.0]],
            index=pd.DatetimeIndex(["2024-12-20"]),
            columns=pd.MultiIndex.from_tuples(
                [
                    ("Open", "QQQ"),
                    ("Adj Close", "SPY"),
                    ("Close", "SPY"),
                    ("Open", "SPY"),
                ],
                names=["Price", "Ticker"],
            ),
        )
        with patch.object(lesson.yf, "download", return_value=raw) as fetch:
            bar = lesson.fetch().iloc[0].to_dict()
        self.assertEqual(
            bar,
            {"Date": "2024-12-20", "Open": 101.0, "Close": 100.0, "Adj Close": 90.0},
        )
        self.assertIs(fetch.call_args.kwargs["auto_adjust"], False)

    def test_adjusted_gain_can_coexist_with_a_losing_intraday_fill(self):
        lesson = load(EXAMPLES / "125_execution_labels.py")
        bars = pd.DataFrame(
            {
                "Date": ["2024-12-20", "2024-12-23"],
                "Open": [98.0, 104.0],
                "Close": [100.0, 100.0],
                "Adj Close": [90.0, 100.0],
            }
        )
        result = lesson.explore(bars.iloc[::-1])
        self.assertEqual(len(result), 1)  # no fabricated last label
        row = result.iloc[0]
        self.assertEqual((row["Signal date"], row["Trade date"]), tuple(bars.Date))
        self.assertAlmostEqual(row["Adjusted overnight bp"], 10000 * (104 / 90 - 1))
        self.assertAlmostEqual(row["Session bp"], 10000 * (100 / 104 - 1))
        self.assertAlmostEqual(row["Next adjusted bp"], 10000 * (100 / 90 - 1))
        self.assertAlmostEqual(row["Rebuilt bp"], row["Next adjusted bp"])
        bars.loc[0, "Adj Close"] = np.nan
        with self.assertRaises(ValueError):
            lesson.explore(bars)

    def test_adjusted_scale_changes_the_mixed_basis_shortcut_but_not_returns(self):
        result = (
            load(EXAMPLES / "125_execution_labels.py")
            .basis_case()
            .set_index("Adjusted scale")
        )
        np.testing.assert_allclose(
            result["Adjusted overnight bp"], 10000 * (102 / 98 - 1)
        )
        np.testing.assert_allclose(result["Session bp"], 10000 * (100 / 102 - 1))
        np.testing.assert_allclose(result["Rebuilt bp"], 10000 * (100 / 98 - 1))
        wrong = result["Mixed-basis gap bp (wrong)"]
        self.assertAlmostEqual(wrong.at[1.0], result.at[1.0, "Adjusted overnight bp"])
        self.assertAlmostEqual(wrong.at[0.8], 10000 * (102 / (0.8 * 98) - 1))
        self.assertNotAlmostEqual(
            wrong.at[0.8], result.at[0.8, "Adjusted overnight bp"]
        )

    def test_rule_account_reconciles_and_an_opening_gap_cannot_change_the_order(self):
        lesson = load(EXAMPLES / "130_trend_tickets.py")
        bars = practice_frame(162)
        day = lesson.explore(bars)
        prices = bars.set_index("Date")
        five = (
            prices["Adj Close"].pct_change(5, fill_method=None).loc[day["Signal date"]]
        )
        np.testing.assert_array_equal(day.Enter, five.gt(0))
        self.assertEqual(
            day["Trade date"].tolist(),
            prices.loc["2025-01-01":"2025-12-31"].index.tolist(),
        )
        net = day.Shares * (
            day["Close USD"]
            - day["Open USD"]
            - (day["Close USD"] + day["Open USD"]) * tr.FEE_BP / 10000
        )
        np.testing.assert_allclose(day["Equity USD"], tr.START_USD + net.cumsum())
        fill = day.loc[day.Shares.gt(0)].iloc[0]
        bars.loc[bars.Date.eq(fill["Trade date"]), "Open"] = fill["Limit USD"] + 1
        changed = lesson.explore(bars).loc[fill.name]
        self.assertEqual(
            (changed.Enter, changed.Requested, changed.Shares),
            (True, fill.Requested, 0),
        )

    def test_models_share_the_rule_calendar_but_cannot_see_holdout_labels(self):
        ml = load(EXAMPLES / "137_forecast_target_audit.py")
        rule = load(EXAMPLES / "130_trend_tickets.py")
        bars = practice_frame(162)
        tickets = rule.explore(bars)
        result = ml.explore(bars).set_index("Policy")
        self.assertEqual(
            set(result.index),
            {
                "Five-day rule",
                "Training mean",
                "Ridge: close to close",
                "Ridge: open to close",
            },
        )
        self.assertTrue(result["Sessions"].eq(len(tickets)).all())
        self.assertTrue(
            result["First test session"].eq(tickets["Trade date"].iloc[0]).all()
        )
        self.assertTrue(
            result["Last test session"].eq(tickets["Trade date"].iloc[-1]).all()
        )
        fixed = result.loc["Five-day rule"]
        self.assertAlmostEqual(fixed["Ending USD"], tickets["Equity USD"].iloc[-1])
        self.assertTrue(
            pd.isna(fixed["Session RMSE bp"])
        )  # the rule does not forecast a magnitude
        first = tickets.iloc[0]
        # Reconstruct the training-mean forecast from ordinary bars, not from the model's helper.
        values = bars.set_index("Date")
        session = (values.Close / values.Open - 1) * 10000
        known = session.iloc[21:].loc[lambda s: s.index < first["Signal date"]]
        mean = result.loc["Training mean"]
        self.assertEqual(mean["Last fit outcome"], known.index[-1])
        self.assertEqual(mean["Train N"], len(known))
        self.assertAlmostEqual(mean["First forecast bp"], known.mean())
        actual = session.loc[tickets["Trade date"]]
        self.assertAlmostEqual(
            mean["Session RMSE bp"], np.sqrt(((actual - known.mean()) ** 2).mean())
        )
        # A shock to the first outcome must not change any model's first forecast.
        bars.loc[bars.Date.eq(first["Trade date"]), ["Close", "Adj Close"]] *= 1.15
        changed = ml.explore(bars).set_index("Policy")
        pd.testing.assert_series_equal(
            changed["First forecast bp"], result["First forecast bp"]
        )
        self.assertNotEqual(
            changed.loc["Training mean", "Session RMSE bp"], mean["Session RMSE bp"]
        )
        with self.assertRaisesRegex(ValueError, "training"):
            ml.explore(bars.loc[bars.Date >= "2024-12-01"])

    def test_session_rmse_cannot_improve_by_omitting_a_test_date(self):
        score = load(EXAMPLES / "137_forecast_target_audit.py").session_rmse
        dates = ["2025-01-06", "2025-01-07"]
        actual = pd.Series([0.0, 100.0], index=dates)
        full = pd.Series([0.0, 0.0], index=dates)
        self.assertAlmostEqual(score(full, actual), 100 / np.sqrt(2))
        with self.assertRaisesRegex(ValueError, "same unique dates"):
            score(full.iloc[:1], actual)
        duplicate = pd.Index([dates[0], dates[0]])
        with self.assertRaisesRegex(ValueError, "same unique dates"):
            score(full.set_axis(duplicate), actual.set_axis(duplicate))
        for bad in (pd.NA, np.inf):
            partial = pd.Series([0.0, bad], index=dates, dtype="Float64")
            with self.subTest(bad=bad):
                with self.assertRaisesRegex(ValueError, "finite forecast and outcome"):
                    score(partial, actual)
                with self.assertRaisesRegex(ValueError, "finite forecast and outcome"):
                    score(full, partial)

    def test_lower_session_rmse_can_lose_after_fees_at_the_same_fill_count(self):
        ml = load(EXAMPLES / "137_forecast_target_audit.py")
        result = ml.decision_case().set_index("Policy")
        a, b = result.loc["Forecast A"], result.loc["Forecast B"]
        self.assertEqual(a.Orders, 1)
        self.assertEqual(b.Orders, 1)
        self.assertEqual(a.Fills, 1)
        self.assertEqual(b.Fills, 1)
        self.assertAlmostEqual(
            a["Session RMSE bp"], np.sqrt((1 + 4 + 100 + 289 + 1) / 5)
        )
        self.assertAlmostEqual(
            b["Session RMSE bp"], np.sqrt((4900 + 3600 + 16 + 1 + 1600) / 5)
        )
        self.assertAlmostEqual(a["Filled gross bp"], 4)
        self.assertAlmostEqual(b["Filled gross bp"], 25)
        self.assertAlmostEqual(a["Ending USD"], 10000 + 98 * (0.04 - 200.04 * 0.0005))
        self.assertAlmostEqual(b["Ending USD"], 10000 + 97 * (0.25 - 200.25 * 0.0005))
        self.assertLess(a["Session RMSE bp"], b["Session RMSE bp"])
        self.assertLess(a["Ending USD"], tr.START_USD)
        self.assertGreater(b["Ending USD"], tr.START_USD)

    def test_an_overnight_only_market_separates_the_two_ridge_labels(self):
        ml = load(EXAMPLES / "137_forecast_target_audit.py")
        dates = practice_frame(162).Date
        close = 100 * np.cumprod(np.full(len(dates), 1.002))
        bars = pd.DataFrame(
            {"Date": dates, "Open": close, "Close": close, "Adj Close": close}
        )
        result = ml.explore(bars).set_index("Policy")
        whole, session = (
            result.loc["Ridge: close to close"],
            result.loc["Ridge: open to close"],
        )
        self.assertAlmostEqual(whole["First forecast bp"], 20.0)
        self.assertEqual(whole.Fills, whole.Sessions)
        self.assertLess(whole["Net return %"], 0)  # all the price gain preceded entry
        self.assertEqual(
            (session["Session RMSE bp"], session.Fills, session["Net return %"]),
            (0.0, 0, 0.0),
        )
