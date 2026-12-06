"""Clock, accounting, and forecast evidence for the paper-based sector experiment."""

import unittest

import numpy as np
import pandas as pd
from test_course import EXAMPLES, ROOT, load


class ResearchCapstone(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import ml_research as research
        from sector_replay import load_panel

        cls.research = research
        cls.panel, cls.stamp = load_panel()
        cls.rows = research.dataset(cls.panel)
        cls.results = research.experiment(cls.rows)

    def test_nullable_prices_or_volume_cannot_silently_remove_research_weeks(self):
        for field in ("Adj Close", "Volume"):
            panel = self.panel.copy()
            panel[field] = panel[field].astype("Float64")
            missing = panel.Date.eq("2025-06-03") & panel.Ticker.eq("XLK")
            self.assertEqual(missing.sum(), 1)
            panel.loc[missing, field] = pd.NA
            with (
                self.subTest(field=field),
                self.assertRaisesRegex(ValueError, "complete positive"),
            ):
                self.research.dataset(panel)

    def test_label_clock_and_future_price_cannot_change_decisions(self):
        r = self.research
        p = self.results["predictions"]
        self.assertFalse(p.duplicated(["Signal date", "Ticker"]).any())
        self.assertTrue((p["Last training exit"] < p["Fit as of"]).all())
        self.assertTrue((p["Fit as of"] <= p["Signal date"]).all())
        self.assertTrue(((p["Signal date"] < p["Entry"]) & (p.Entry < p.Exit)).all())
        self.assertEqual(
            p.groupby("Signal date").Ticker.nunique().unique().tolist(), [11]
        )
        self.assertTrue(p.Entry.min() >= "2025-01-01" and p.Exit.max() <= "2025-12-31")
        clocks = p[["Entry", "Exit"]].drop_duplicates()
        self.assertEqual(clocks.Entry.tolist()[1:], clocks.Exit.tolist()[:-1])
        one = p.iloc[0]
        prices = self.panel.pivot(index="Date", columns="Ticker", values="Adj Close")
        returns = prices.loc[one.Exit] / prices.loc[one.Entry] - 1
        self.assertAlmostEqual(
            one["Relative bp"], 1e4 * (returns[one.Ticker] - returns.mean())
        )
        altered = self.panel.copy()
        altered.loc[
            altered.Date.eq(one.Exit) & altered.Ticker.eq(one.Ticker), "Adj Close"
        ] *= 1.5
        other = r.predict(r.dataset(altered))
        first = p["Signal date"].eq(one["Signal date"])
        for col in [*r.FEATURES, "Ridge bp", "Stumps bp", "Boosting bp"]:
            np.testing.assert_allclose(other.loc[first, col], p.loc[first, col])
        self.assertNotEqual(
            other.loc[first, "Relative bp"].iloc[0], p.loc[first, "Relative bp"].iloc[0]
        )

    def test_cross_sectional_metrics_and_costs_reconcile(self):
        p, w, summary = (self.results[k] for k in ["predictions", "weekly", "summary"])
        for row in summary.to_dict("records"):
            name = row["Method"]
            a = w[w.Method == name]
            self.assertAlmostEqual(row["Net return %"], 100 * ((1 + a.Net).prod() - 1))
            weights = p.pivot(index="Exit", columns="Ticker", values=f"{name} weight")
            moves = p.pivot(index="Exit", columns="Ticker", values="Return")
            np.testing.assert_allclose(weights.sum(axis=1), 1.0)
            gross = (weights * moves).sum(axis=1)
            drift = (weights * (1 + moves)).div(1 + gross, axis=0).shift().fillna(0)
            traded = (weights - drift).abs().sum(axis=1)
            np.testing.assert_allclose(a.Net, (1 - 0.0005 * traded) * (1 + gross) - 1)
            if name in ["Ridge", "Stumps", "Boosting"]:
                target = p["Relative bp"]
                expected = (
                    1 - (target - p[f"{name} bp"]).pow(2).sum() / target.pow(2).sum()
                )
                self.assertAlmostEqual(row["OOS R2 %"], 100 * expected)
                self.assertEqual(row["IC weeks"], a["Rank IC"].count())
        tied = pd.DataFrame([[4.0, 3.0, 2.0, 2.0, 0.0], [1.0] * 5])
        np.testing.assert_allclose(
            self.research.top_three(tied), [[1 / 3, 1 / 3, 1 / 6, 1 / 6, 0], [0.2] * 5]
        )
        by_sector = self.results["sectors"].set_index("Ticker")
        for ticker, g in p.groupby("Ticker"):
            for name in ["Ridge", "Boosting"]:
                self.assertAlmostEqual(
                    by_sector.at[ticker, f"{name} mean weight %"],
                    100 * g[f"{name} weight"].mean(),
                )
                den = g["Relative bp"].pow(2).sum()
                self.assertAlmostEqual(
                    by_sector.at[ticker, f"{name} R2 %"],
                    100 * (1 - (g[f"{name} bp"] - g["Relative bp"]).pow(2).sum() / den),
                )

    def test_paired_bootstrap_uses_weeks_and_preserves_a_constant_difference(self):
        low, high = self.research.interval(np.ones(24))
        self.assertEqual((low, high), (1.0, 1.0))
        self.assertTrue(np.isnan(self.research.interval(np.ones(5))).all())
        ci = self.results["uncertainty"].iloc[0]
        p = self.results["predictions"]
        labels = p["Relative bp"]
        delta = (labels - p["Ridge bp"]).pow(2) - (labels - p["Boosting bp"]).pow(2)
        weekly = delta.groupby(p["Signal date"]).mean()
        self.assertEqual(ci["Weeks"], len(weekly))
        self.assertAlmostEqual(ci["Mean difference"], weekly.mean())
        np.testing.assert_allclose(
            [ci["Lower 95%"], ci["Upper 95%"]], self.research.interval(weekly)
        )
        additive = (labels - p["Stumps bp"]).pow(2) - (labels - p["Boosting bp"]).pow(2)
        self.assertAlmostEqual(
            self.results["uncertainty"]
            .set_index("Paired contrast")
            .at["Stumps MSE minus boosting MSE", "Mean difference"],
            additive.groupby(p["Signal date"]).mean().mean(),
        )

    def test_rebuilt_page_and_exports_are_the_results_of_the_offline_run(self):
        page = (ROOT / "lessons/132_ridge_returns.html").read_text()
        self.assertIn('id="paper-lab"', page)
        for key, frame in self.results.items():
            url = f"../assets/ml_research/{key}.csv"
            self.assertIn(url, page)
            exported = pd.read_csv(ROOT / "assets/ml_research" / f"{key}.csv")
            self.assertTrue(exported.pop("Captured UTC").eq(self.stamp).all())
            pd.testing.assert_frame_equal(exported, frame, check_dtype=False, atol=1e-9)

    def test_sector_family_audit_keeps_rankings_separate_from_evidence(self):
        audit = self.research.family_audit(self.results["weekly"]).set_index("Method")
        self.assertTrue(audit["Weeks"].eq(51).all())
        self.assertEqual(audit["Mean active bp/week"].idxmax(), "Stumps")
        self.assertAlmostEqual(
            audit.at["Stumps", "Mean active bp/week"], 11.358139, places=5
        )
        self.assertAlmostEqual(
            audit.at["Stumps", "Joint lower 95% bp/week"], -12.098136, places=5
        )
        self.assertTrue(
            audit["Joint lower 95% bp/week"]
            .le(audit["Individual lower 95% bp/week"])
            .all()
        )
        self.assertTrue(audit["Evidence"].eq("No positive lower bound").all())

    def test_sector_family_audit_preserves_common_week_dependence(self):
        r = self.research
        dates = pd.date_range("2025-01-03", periods=24, freq="W-FRI").strftime(
            "%Y-%m-%d"
        )
        frame = pd.DataFrame(
            {
                name: (
                    0.0
                    if name == "Equal weight"
                    else 0.01 + np.tile([-0.001, 0.001], 12)
                )
                for name in r.METHODS
            },
            index=dates,
        )
        weekly = (
            frame.rename_axis(index="Exit", columns="Method")
            .stack()
            .rename("Net")
            .reset_index()
        )
        rows = r.family_audit(weekly.iloc[::-1])
        np.testing.assert_allclose(rows["Mean active bp/week"], 100.0)
        # Perfectly dependent challengers are not four independent opportunities.
        np.testing.assert_allclose(
            rows["Joint lower 95% bp/week"], rows["Individual lower 95% bp/week"]
        )
        self.assertTrue(rows["Evidence"].eq("Positive lower bound").all())
        with self.assertRaisesRegex(ValueError, "matched returns"):
            r.family_audit(weekly.iloc[1:])
        with self.assertRaisesRegex(ValueError, "consecutive evaluation weeks"):
            r.family_audit(weekly[weekly.Exit.ne(dates[5])])
        with self.assertRaisesRegex(ValueError, "one dated return"):
            r.family_audit(pd.concat([weekly, weekly.iloc[[0]]], ignore_index=True))
        short = r.family_audit(weekly[weekly.Exit.isin(dates[:5])])
        self.assertTrue(short["Joint lower 95% bp/week"].isna().all())
        flat = r.family_audit(weekly.assign(Net=0.0))
        self.assertTrue(flat["Mean active bp/week"].eq(0).all())
        self.assertTrue(flat["Joint lower 95% bp/week"].isna().all())

    def test_sector_fee_audit_can_reverse_the_rank_without_refitting(self):
        audit = self.research.fee_audit(self.results["predictions"])
        key = "Fee bp per traded dollar"
        net = audit.pivot(index=key, columns="Method", values="Net return %")
        self.assertEqual(
            net.idxmax(axis=1).tolist(), ["Stumps", "Ridge", "Ridge", "Equal weight"]
        )
        self.assertTrue(net.diff().iloc[1:].le(0).all().all())
        self.assertGreater(net.at[5, "Stumps"], net.at[5, "Equal weight"])
        self.assertLess(net.at[15, "Stumps"], net.at[15, "Equal weight"])
        self.assertAlmostEqual(net.at[20, "Ridge"], 13.022464, places=5)
        self.assertTrue(audit["Weeks"].eq(51).all())
        self.assertTrue(
            audit.loc[audit.Method.eq("Equal weight"), "Excess vs equal weight pp"]
            .eq(0)
            .all()
        )

    def test_sector_fee_audit_balances_inception_cash_and_reports_actual_fees(self):
        r = self.research
        first = self.results["predictions"].iloc[:11].copy()
        first["Return"] = 0.0
        audit = r.fee_audit(first)
        rate = audit["Fee bp per traded dollar"] / 10_000
        np.testing.assert_allclose(audit["Mean gross traded %"], 100 / (1 + rate))
        np.testing.assert_allclose(
            audit["Fees per 100 starting NAV"], 100 * rate / (1 + rate)
        )
        np.testing.assert_allclose(
            audit["Net return %"], -audit["Fees per 100 starting NAV"]
        )
        with self.assertRaisesRegex(ValueError, "fixed sector universe"):
            r.fee_audit(first.iloc[:-1])

    def test_single_asset_bridge_scores_against_zero_not_the_test_mean(self):
        from test_ml_labs import prices

        lab = load(next(EXAMPLES.glob("132_*.py")))
        rows = lab.explore(prices(300)).set_index("Forecast")
        expected = 100 * (1 - (rows["RMSE pp"] / rows.at["Zero", "RMSE pp"]) ** 2)
        np.testing.assert_allclose(rows["OOS R2 vs zero %"], expected, atol=1e-11)
        flat = prices(100).assign(SPY=100.0)
        self.assertTrue(lab.explore(flat)["OOS R2 vs zero %"].isna().all())
