"""Hand-checkable MPT contrasts, plus a leakage probe at the rebalance boundary."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from test_course import EXAMPLES, load


def lesson(n):
    (path,) = EXAMPLES.glob(f"{n}_*.py")
    return load(path)


def prices(moves):
    r = np.asarray(moves)
    p = 100 * np.vstack([np.ones(3), np.cumprod(1 + r, axis=0)])
    return pd.DataFrame(p, columns=["SPY", "TLT", "GLD"]).assign(
        Date=pd.bdate_range("2023-12-18", periods=len(p)).strftime("%Y-%m-%d")
    )


class ModernPortfolio(unittest.TestCase):
    def setUp(self):
        self.tape = prices(
            [
                [0.02, -0.01, 0],
                [-0.01, 0.02, 0.01],
                [0.01, 0, -0.01],
                [0.003, 0.002, 0.001],
            ]
            * 5
        )

    def test_download_selects_adjusted_fields_in_declared_order(self):
        import quant_input as q

        raw = self.tape.set_index("Date")[["GLD", "TLT", "SPY"]]
        quotes = pd.concat({"Close": raw * 2, "Adj Close": raw}, axis=1)
        with patch.object(q.yf, "download", return_value=quotes) as request:
            result = lesson(201).fetch()
        self.assertFalse(request.call_args.kwargs["auto_adjust"])
        self.assertEqual(request.call_args.kwargs["end"], "2025-01-01")
        self.assertEqual(result.columns.tolist(), ["Date", "SPY", "TLT", "GLD"])
        np.testing.assert_allclose(result.iloc[1, 1:].astype(float), [102, 99, 100])

    def test_time_series_and_ticker_first_calls_recover_the_same_prices(self):
        raw = self.tape.set_index("Date")[["SPY", "TLT", "GLD"]]
        history = lesson(202)
        with patch.object(history.yf, "Ticker") as ticker:
            ticker.return_value.history.side_effect = [
                pd.DataFrame({"Close": raw[s]}) for s in raw
            ]
            from_history = history.fetch()
            self.assertTrue(
                all(
                    call.kwargs["auto_adjust"]
                    for call in ticker.return_value.history.call_args_list
                )
            )
        grouped = lesson(203)
        quotes = pd.concat(
            {s: pd.DataFrame({"Close": 2 * raw[s], "Adj Close": raw[s]}) for s in raw},
            axis=1,
        )
        with patch.object(grouped.yf, "download", return_value=quotes) as download:
            from_batch = grouped.fetch()
            self.assertEqual(download.call_args.kwargs["group_by"], "ticker")
        pd.testing.assert_frame_equal(from_history, from_batch)
        np.testing.assert_allclose(from_batch.iloc[:, 1:], raw)

    def test_round_trip_uncertainty_and_window_endpoints(self):
        tape = prices([[0.1, 0, 0], [-0.1, 0, 0]])
        mean = lesson(202).explore(tape).set_index("Asset").loc["SPY"]
        self.assertAlmostEqual(mean["Arithmetic %"], 0)
        self.assertLess(mean["Growth %"], 0)
        err = lesson(217).explore(tape).set_index("Asset").loc["SPY"]
        self.assertAlmostEqual(err["SE pp"], 100 * 252 * 0.1)
        self.assertAlmostEqual(err["Upper %"] - err["Lower %"], 2 * 1.96 * err["SE pp"])
        curve = lesson(205).explore(tape)
        self.assertEqual(curve["SPY %"].iloc[[0, -1]].tolist(), [0, 100])
        self.assertAlmostEqual(curve["Vol %"].iloc[0], 0)
        windows = lesson(218).explore(self.tape)
        self.assertEqual(windows["Fit through"].nunique(), 1)
        self.assertGreater(windows["Fit from"].iat[1], windows["Fit from"].iat[0])

    def test_no_finite_tangent_to_riskless_positive_excess(self):
        tape = prices([[0.01, -0.01, 0.002], [-0.01, 0.01, 0.002]] * 3)
        with self.assertRaisesRegex(ValueError, "zero risk"):
            lesson(210).explore(tape)

    def test_binding_cash_limit_can_break_fund_separation(self):
        # The two independent shocks give SPY the higher mean and risk; the
        # maximum-Sharpe fund diversifies. At low aversion all-SPY beats it.
        tape = prices(
            [
                [0.022, 0.006, 0],
                [-0.018, 0.006, 0],
                [0.022, -0.004, 0],
                [-0.018, -0.004, 0],
            ]
            * 5
        )
        row = lesson(212).explore(tape).iloc[0]
        self.assertEqual(row["Risky %"], 100)
        self.assertLess(row["SPY %"], 100)
        expected = row["Mean %"] - row.Aversion * (row["Vol %"] / 100) ** 2 * 50
        self.assertAlmostEqual(row["Line utility %"], expected)
        self.assertGreater(row["Best fully invested utility %"], expected)

    def test_formation_does_not_require_the_holdout_to_exist(self):
        prefix = self.tape[self.tape.Date < "2024-01-01"]
        pd.testing.assert_frame_equal(
            lesson(218).explore(prefix), lesson(218).explore(self.tape)
        )
        with self.assertRaisesRegex(ValueError, "2024"):
            lesson(219).explore(prefix)

    def test_cash_funding_fee_is_not_compounded_terminal_drag(self):
        # Identical rising assets never drift relative to one another.
        row = lesson(220).explore(prices([[0.01] * 3] * 20)).iloc[-1]
        fee = 0.0005
        self.assertAlmostEqual(row["Traded x NAV"], 1 / (1 + fee))
        self.assertAlmostEqual(row["Fees paid USD"], 100 * fee / (1 + fee))
        self.assertAlmostEqual(row["Net USD"], row["Gross USD"] / (1 + fee))
        self.assertGreater(row["Gross USD"] - row["Net USD"], row["Fees paid USD"])

    def test_return_and_covariance_bridges(self):
        tape = self.tape
        r = tape[["SPY", "TLT", "GLD"]].pct_change().iloc[1:]
        weighted = r @ [0.5, 0.3, 0.2]
        np.testing.assert_allclose(
            lesson(201).explore(tape)["Portfolio %"], weighted * 100
        )
        self.assertAlmostEqual(
            lesson(203).explore(tape)["Variance term %²"].sum(),
            weighted.var() * 252 * 10000,
        )
        scenarios = lesson(204).explore(tape).set_index("Correlation")
        self.assertAlmostEqual(
            scenarios.at["Observed", "Vol %"], weighted.std() * np.sqrt(252) * 100
        )
        self.assertGreater(
            scenarios.at["Perfect positive", "Vol %"], scenarios.at["Observed", "Vol %"]
        )
        tape = tape.copy()
        tape.loc[1, "GLD"] = np.nan
        with self.assertRaises(ValueError):
            lesson(201).explore(tape)

    def test_frontier_and_target_are_not_the_whole_opportunity_set(self):
        import modern_portfolio as m

        g = m.grid(m.returns(self.tape))
        self.assertEqual(len(g), 496)
        np.testing.assert_allclose(g[list(m.ASSETS)].sum(axis=1), 1)
        f = lesson(207).explore(self.tape)
        self.assertTrue((f["Mean %"].diff().dropna() > 0).all())
        for vol, mean in zip(f["Vol %"], f["Mean %"]):
            self.assertFalse(
                ((g.vol <= vol / 100 + 1e-12) & (g["mean"] > mean / 100 + 1e-12)).any()
            )
        targets = lesson(208).explore(self.tape)
        self.assertTrue(pd.isna(targets.iloc[-1]["Vol %"]))
        for _, row in targets.iloc[:-1].iterrows():
            possible = g[g["mean"] >= row["Floor %"] / 100 - 1e-12]
            self.assertAlmostEqual(row["Vol %"], possible.vol.min() * 100)

    def test_same_risk_with_different_carry_has_one_frontier_point(self):
        import modern_portfolio as m

        moves = np.array([0.01, -0.02, 0.03, 0] * 8)
        r = pd.DataFrame(
            {s: moves + carry for s, carry in zip(m.ASSETS, [0, 0.001, 0.002])}
        )
        frontier = m.efficient(m.grid(r))
        self.assertEqual(frontier.GLD.tolist(), [1.0])

    def test_risk_aversion_cash_and_constraints(self):
        tape = self.tape
        u = lesson(209).explore(tape)
        self.assertTrue((u["Vol %"].diff().dropna() <= 1e-10).all())
        cal = lesson(211).explore(tape)
        self.assertAlmostEqual(cal["Vol %"].iat[0], 0)
        self.assertAlmostEqual(cal["Mean %"].iat[0], 2)
        self.assertAlmostEqual(
            cal["Vol %"].iat[1], cal["Risky %"].iat[1] * cal["Vol %"].iat[-1] / 100
        )
        clients = lesson(212).explore(tape)
        self.assertTrue((clients["Risky %"].diff().dropna() <= 1e-10).all())
        capped = lesson(213).explore(tape).iloc[-1]
        self.assertLessEqual(max(capped[f"{s} %"] for s in ("SPY", "TLT", "GLD")), 50)
        # If no risky mean beats the assumed cash rate, do not draw an upward tangent.
        low = prices([[-0.01, -0.015, -0.02], [-0.02, -0.01, -0.015]] * 8)
        self.assertTrue((lesson(212).explore(low)["Risky %"] == 0).all())

    def test_model_implied_premia_and_market_identity(self):
        tape = self.tape
        r = tape[["SPY", "TLT", "GLD"]].pct_change().iloc[1:]
        np.testing.assert_allclose(
            lesson(214).explore(tape)["Implied premium %"],
            100 * 4 * 252 * r.cov() @ [0.5, 0.3, 0.2],
            atol=1e-12,
        )
        market = lesson(215).explore(tape).set_index("Asset").loc["SPY"]
        self.assertAlmostEqual(market["Beta"], 1)
        self.assertAlmostEqual(market["Gap pp"], 0)
        shrunk = lesson(216).explore(tape).iloc[-1]
        self.assertAlmostEqual(
            shrunk["Vol %"], lesson(206).explore(tape)["Vol %"].iloc[-1]
        )

    def test_holdout_shock_cannot_change_fitted_weights_or_forecast(self):
        changed = self.tape.copy()
        changed.loc[changed.index[-1], "SPY"] *= 0.5
        a, b = (lesson(219).explore(t) for t in (self.tape, changed))
        pd.testing.assert_frame_equal(
            a.drop(columns="Realized vol %"), b.drop(columns="Realized vol %")
        )
        self.assertNotAlmostEqual(
            a["Realized vol %"].iloc[-1], b["Realized vol %"].iloc[-1]
        )
        rows = lesson(220).explore(changed).set_index("Book")
        r = changed.set_index("Date")[["SPY", "TLT", "GLD"]].pct_change().loc["2024":]
        equal = rows.loc["Equal weight"]
        self.assertEqual(equal["Returns"], len(r))
        self.assertLess(equal["Net USD"], equal["Gross USD"])
        self.assertAlmostEqual(equal["Gross USD"], 100 * (1 + r.mean(axis=1)).prod())
        self.assertLess(equal["Fit through"], equal["Trade at close"])
        self.assertLess(equal["Trade at close"], r.index[0])
