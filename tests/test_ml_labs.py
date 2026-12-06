"""Financial ML timing and score contracts; no Yahoo requests or fixed market outcomes."""

import unittest
from unittest.mock import patch

import ml_input as ml
import numpy as np
import pandas as pd
from test_course import EXAMPLES, load, original_example


def explore(n, f):
    return load(original_example(n)).explore(f)


def prices(n=350):
    rng = np.random.default_rng(8)
    return pd.DataFrame(
        {
            "Date": pd.bdate_range("2020-01-02", periods=n).strftime("%Y-%m-%d"),
            "SPY": 100 * (1 + rng.normal(0, 0.01, n)).cumprod(),
            "TLT": 80 * (1 + rng.normal(0, 0.008, n)).cumprod(),
        }
    )


class MachineLearningLabs(unittest.TestCase):
    def test_duplicate_neighbor_feature_changes_fifth_date_not_available_outcomes(self):
        module = load(next(EXAMPLES.glob("131_*.py")))
        rows = module.duplicate_case()
        separate = rows.loc[rows["Case"].eq("Two features")]
        duplicated = rows.loc[rows["Case"].eq("Copy x")]
        self.assertEqual(
            set(separate["Neighbor date"].iloc[:4]),
            set(duplicated["Neighbor date"].iloc[:4]),
        )
        self.assertEqual(separate["Neighbor date"].iloc[4], "2025-01-10")
        self.assertEqual(duplicated["Neighbor date"].iloc[4], "2025-01-13")
        self.assertTrue(rows["Outcome date"].lt("2025-01-17").all())
        np.testing.assert_allclose(separate["Forecast %"], 0.5)
        np.testing.assert_allclose(duplicated["Forecast %"], -0.5)

    def test_move_mean_and_upper_quantile_win_under_different_losses(self):
        module = load(next(EXAMPLES.glob("134_*.py")))
        distribution, scores = module.quantile_case()
        self.assertEqual(distribution["Absolute move %"].tolist(), [1.0, 5.0])
        self.assertEqual(distribution["Probability"].tolist(), [0.9, 0.1])
        self.assertEqual(
            scores["Target"].tolist(),
            ["Conditional mean", "Conditional 95th percentile"],
        )
        np.testing.assert_allclose(scores["Forecast %"], [1.4, 5.0])
        np.testing.assert_allclose(scores["Expected squared error pp^2"], [1.44, 14.4])
        np.testing.assert_allclose(scores["Expected 95% pinball loss pp"], [0.36, 0.18])
        np.testing.assert_allclose(scores["Strict exceedance %"], [10.0, 0.0])

    def test_lower_quantile_size_is_fixed_before_realized_risk_budget_breach(self):
        module = load(next(EXAMPLES.glob("151_*.py")))
        audit = module.risk_budget_case()
        self.assertEqual(audit["Shares"].tolist(), [46, 46])
        np.testing.assert_allclose(
            audit["Allocation %"], 10_000 / (200 + module.tr.HURDLE)
        )
        np.testing.assert_allclose(audit["Loss budget USD"], [100, 100])
        np.testing.assert_allclose(audit["Net loss USD"], [96.554, 234.485])
        self.assertEqual(audit["Above budget"].tolist(), ["No", "Yes"])

    def test_gaussian_bayes_counts_duplicate_evidence_twice_and_needs_both_classes(
        self,
    ):
        module = load(next(EXAMPLES.glob("147_*.py")))
        audit = module.evidence_case()
        self.assertEqual(audit["Order"].tolist(), ["No", "Yes"])
        single, double = audit["Success odds"]
        self.assertAlmostEqual(single, np.exp(0.12))
        self.assertAlmostEqual(double, single**2)
        training = pd.DataFrame({"x": [0.0, 1.0], module.tr.Y: [0.0, 0.0]})
        with self.assertRaisesRegex(ValueError, "both fee-clearing"):
            module.decide(training, training, columns=["x"])
        training = training.assign(x=0.0, **{module.tr.Y: [0.0, 20.0]})
        with self.assertRaisesRegex(ValueError, "variation"):
            module.decide(training, training, columns=["x"])

    def test_probability_budget_reconciles_to_actual_cash_spent(self):
        module = load(next(EXAMPLES.glob("146_*.py")))
        np.testing.assert_allclose(
            module.cash_fraction([0.5, 0.55, 0.6, 0.7, 0.9]), [0, 0.25, 0.5, 1, 1]
        )
        self.assertEqual(float(module.cash_fraction(0.70)), 1)
        audit = module.budget_case()
        self.assertEqual(audit["Requested"].tolist(), [24, 24, 0])
        self.assertEqual(audit["Filled"].tolist(), [24, 0, 0])
        np.testing.assert_allclose(audit["Reserved USD"], [2449.224, 2449.224, 0])
        np.testing.assert_allclose(audit["Spent USD"], [2401.2, 0, 0])
        np.testing.assert_allclose(audit["Rounding USD"], [50.776, 50.776, 50])
        np.testing.assert_allclose(audit["Released USD"], [48.024, 2449.224, 0])
        np.testing.assert_allclose(
            audit["Budget USD"] - audit["Spent USD"],
            audit["Rounding USD"] + audit["Released USD"],
        )

    def test_veto_can_raise_win_rate_while_lowering_net_pnl_on_the_same_tickets(self):
        module = load(next(EXAMPLES.glob("145_*.py")))
        audit = module.veto_case()
        self.assertEqual(audit["Veto shares"].tolist(), [97, 0, 0])
        self.assertEqual(audit["Average shares"].tolist(), [97, 97, 97])
        np.testing.assert_allclose(audit["Veto net USD"], [19.38545, 0, 0])
        np.testing.assert_allclose(
            audit["Average net USD"], [19.38545, 48.4709, -29.0903]
        )
        self.assertGreater(audit["Average net USD"].sum(), audit["Veto net USD"].sum())

    def test_fee_stress_on_orders_differs_from_fees_known_before_ordering(self):
        module = load(next(EXAMPLES.glob("138_*.py")))
        audit = module.fee_case()
        self.assertEqual(audit["Order"].tolist(), ["Yes", "Yes", "No"])
        self.assertEqual(audit["Shares"].tolist(), [97, 97, 0])
        self.assertEqual(audit["Quoted bp/side"].tolist(), [5, 5, 15])
        self.assertEqual(audit["Charged bp/side"].tolist(), [5, 15, 15])
        np.testing.assert_allclose(
            audit["Hurdle bp"], [10.0050025, 10.0050025, 30.0450676]
        )
        np.testing.assert_allclose(audit["Net USD"], [9.6903, -9.7291, 0])
        self.assertEqual(module.tr.fee_hurdle(0), 0)
        with self.assertRaisesRegex(ValueError, "fee must be finite"):
            module.tr.fee_hurdle(10_000)

    def test_neighbor_votes_handle_exact_matches_and_a_single_training_class(self):
        module = load(next(EXAMPLES.glob("142_*.py")))
        audit = module.vote_case()
        self.assertEqual(audit["Contributing neighbors"].tolist(), [5, 35])
        np.testing.assert_allclose(audit["Vote %"], [100, 100 * 5 / 35])
        self.assertEqual(audit["Order"].tolist(), ["Yes", "No"])
        tr = module.tr
        train = pd.DataFrame(0.0, index=range(35), columns=tr.X)
        query = train[tr.X].iloc[:2].copy()
        for outcome, expected in ((tr.HURDLE, 0), (20, 1)):
            train[tr.Y] = outcome
            for weights in ("distance", "uniform"):
                vote, order = module.decide(train, query, weights=weights)
                np.testing.assert_allclose(vote, [expected, expected])
                self.assertEqual(order.tolist(), [bool(expected)] * 2)

    def test_neighbor_vote_breaks_cutoff_ties_by_signal_date(self):
        module = load(next(EXAMPLES.glob("142_*.py")))
        audit = module.tie_case()
        np.testing.assert_allclose(audit["Vote %"], [100 * 20 / 35] * 2)
        self.assertEqual(audit["Order"].tolist(), [True, True])

    def test_leaf_support_and_order_do_not_imply_fill(self):
        module = load(next(EXAMPLES.glob("141_*.py")))
        audit = module.leaf_case()
        np.testing.assert_allclose(audit["Root split"], 1)
        self.assertEqual(audit["Leaf train N"].tolist(), [40, 40, 40])
        self.assertEqual(audit["Leaf mean bp"].tolist(), [6, 18, 18])
        self.assertEqual(audit["Order"].tolist(), ["No", "Yes", "Yes"])
        self.assertEqual(audit["Limit USD"].tolist(), [102, 102, 102])
        self.assertEqual(audit["Shares"].tolist(), [0, 97, 0])

    def test_lasso_duplicate_columns_mask_disagreeing_forecasts_off_support(self):
        module = load(next(EXAMPLES.glob("139_*.py")))
        audit = module.duplicate_case().set_index("Column order")
        np.testing.assert_allclose(
            audit[["A slope bp", "B slope bp"]], [[8, 0], [0, 8]]
        )
        np.testing.assert_allclose(audit["Max training forecast gap bp"], 0)
        np.testing.assert_allclose(audit["Agree forecast bp"], [20, 20])
        np.testing.assert_allclose(audit["Disagree forecast bp"], [20, 4])
        self.assertEqual(audit["Order on disagreement"].tolist(), ["Yes", "No"])

    def test_robust_training_does_not_clip_realized_trade_losses(self):
        module = load(next(EXAMPLES.glob("140_*.py")))
        rows = module.outlier_case().set_index(["Training", "Method"])
        self.assertEqual(rows["Order"].tolist(), ["Yes", "Yes", "Yes", "No"])
        self.assertGreater(rows.at[("Outlier", "Huber"), "Forecast bp"], 10.01)
        self.assertLess(rows.at[("Outlier", "OLS"), "Forecast bp"], 10.0)
        self.assertEqual(rows["Shares"].tolist(), [97, 97, 97, 0])
        np.testing.assert_allclose(rows["Gross USD"], [-194, -194, -194, 0])
        np.testing.assert_allclose(rows["Costs USD"], [9.603, 9.603, 9.603, 0])
        np.testing.assert_allclose(rows["Net USD"], [-203.603, -203.603, -203.603, 0])

    def test_analogue_selection_audits_bond_feature_and_ties_on_the_same_dates(self):
        dates = pd.date_range("2024-01-01", periods=21).strftime("%Y-%m-%d")
        train = pd.DataFrame(0.0, index=dates[:20], columns=ml.FEATURES)
        train["SPY 1d %"] = [0.0] * 10 + [1.0] * 10
        train["TLT 5d %"] = [10.0] * 10 + [0.0] * 10
        train[ml.TARGET] = [1.0] * 10 + [-1.0] * 10
        train["Outcome date"] = dates[1:]
        query = pd.DataFrame(0.0, index=["2024-01-31"], columns=ml.FEATURES)
        query["SPY 1d %"] = 0.4
        query[ml.TARGET] = 3.0
        reverse = train.iloc[::-1]  # tie-break does not depend on reference row order
        with (
            patch.object(ml, "dataset"),
            patch.object(ml, "split", return_value=(reverse, query)),
        ):
            audit = explore(106, None)
        self.assertEqual(audit["Neighbor date"].tolist(), list(dates[10:15]))
        self.assertEqual(audit["Neighbor outcome date"].tolist(), list(dates[11:16]))
        self.assertEqual(audit["Stock-only neighbor date"].tolist(), list(dates[:5]))
        self.assertEqual(audit["Stock-only outcome date"].tolist(), list(dates[1:6]))
        self.assertTrue(audit["Shared neighbor dates"].eq(0).all())
        self.assertTrue(audit["Forecast %"].eq(-1).all())
        self.assertTrue(audit["Stock-only forecast %"].eq(1).all())

    def test_nearest_frozen_state_can_still_be_far_from_every_training_member(self):
        columns = ["SPY 20d vol %", "TLT 5d %"]
        train = pd.DataFrame(
            [[1.0, 1.0], [3.0, 3.0], [9.0, 9.0], [11.0, 11.0]], columns=columns
        )
        test = pd.DataFrame(
            [[2.0, 2.0, 1.0], [11.0, 11.0, -2.0], [20.0, 20.0, 4.0]],
            columns=[*columns, ml.TARGET],
        )
        module = load(next(EXAMPLES.glob("135_*.py")))
        with (
            patch.object(ml, "dataset"),
            patch.object(ml, "split", return_value=(train, test)),
        ):
            audit = module.explore(None)
            test[ml.TARGET] *= 2
            changed = module.explore(None)
        np.testing.assert_allclose(audit["Center daily vol %"], [2, 10])
        np.testing.assert_allclose(audit["Max training distance"], np.sqrt(2 / 17))
        self.assertEqual(audit["Test N"].tolist(), [1, 2])
        self.assertEqual(audit["Beyond training distance N"].tolist(), [0, 1])
        self.assertEqual(audit["Next absolute move %"].tolist(), [1, 3])
        pd.testing.assert_frame_equal(audit.iloc[:, :-1], changed.iloc[:, :-1])

    def test_frozen_states_do_not_claim_volatility_order_when_the_centers_tie(self):
        columns = ["SPY 20d vol %", "TLT 5d %"]
        train = pd.DataFrame(
            [[2.0, -3.0], [2.0, -1.0], [2.0, 3.0], [2.0, 5.0]], columns=columns
        )
        test = pd.DataFrame(
            [[2.0, -2.0, 8.0], [2.0, 4.0, -1.0]], columns=[*columns, ml.TARGET]
        )
        run = load(next(EXAMPLES.glob("135_*.py"))).explore
        with (
            patch.object(ml, "dataset"),
            patch.object(ml, "split", return_value=(train, test)),
        ):
            report = run(None)
        self.assertEqual(
            report["State"].tolist(),
            ["Lower bond-momentum center", "Higher bond-momentum center"],
        )
        np.testing.assert_allclose(report["Center daily vol %"], [2, 2])
        np.testing.assert_allclose(report["Center TLT 5d %"], [-2, 4])
        self.assertEqual(report["Next absolute move %"].tolist(), [8, 1])

    def test_mixture_case_can_be_more_decisive_on_a_worse_fit(self):
        rows = load(next(EXAMPLES.glob("135_*.py"))).mixture_case()
        self.assertEqual(rows["Observation x"].tolist(), [0, 1, 8])
        np.testing.assert_allclose(
            rows["Right component %"], [50, 88.0797077978, 99.9999887465]
        )
        np.testing.assert_allclose(
            rows["Mixture log-density"], [-1.4189385332, -1.4851577027, -26.1120856012]
        )
        self.assertGreater(
            rows.at[2, "Right component %"], rows.at[1, "Right component %"]
        )
        self.assertLess(
            rows.at[2, "Mixture log-density"], rows.at[1, "Mixture log-density"]
        )

    def test_local_tail_neighbor_cutoff_tie_is_by_date_not_outcome(self):
        import trade_replay as tr

        dates = pd.bdate_range("2024-01-02", periods=61).strftime("%Y-%m-%d")
        train = pd.DataFrame(0.0, index=dates, columns=tr.X)
        train[tr.Y] = -200.0
        train.at[dates[-1], tr.Y] = -1200.0
        query = train[tr.X].iloc[:2].copy()
        run = load(next(EXAMPLES.glob("153_*.py"))).decide
        tail, target = run(train, query)
        np.testing.assert_allclose(tail, [-200, -200])
        np.testing.assert_allclose(target, [100 / (200 + tr.HURDLE)] * 2)
        reversed_tail, reversed_target = run(train.iloc[::-1], query)
        np.testing.assert_array_equal(reversed_tail, tail)
        np.testing.assert_array_equal(reversed_target, target)
        # Move that adverse outcome to an eligible date; it now enters the tail.
        train.at[dates[0], tr.Y] = -1200.0
        np.testing.assert_allclose(run(train, query)[0], [-2200 / 6] * 2)

    def test_payoff_fit_cannot_count_an_unknown_return_as_a_non_up_day(self):
        import trade_replay as tr

        run = load(next(EXAMPLES.glob("150_*.py"))).decide
        train = pd.DataFrame(0.0, index=range(4), columns=tr.X)
        query = train[tr.X].iloc[:1]
        train[tr.Y] = [45.0, 45.0, -30.0, np.nan]
        with self.assertRaisesRegex(ValueError, "finite training returns"):
            run(train, query)
        for bad in (pd.NA, np.inf, -np.inf):
            train[tr.Y] = pd.array([45.0, 45.0, -30.0, bad], dtype="Float64")
            with (
                self.subTest(bad=bad),
                self.assertRaisesRegex(ValueError, "finite training returns"),
            ):
                run(train, query)
        train[tr.Y] = [45.0, 45.0, -30.0, 0.0]
        score, order = run(train, query)
        np.testing.assert_allclose(score, [15.0])
        self.assertTrue(order.item())
        with self.assertRaisesRegex(ValueError, "both up and non-up"):
            run(train.iloc[:2], query)

    def test_local_tail_refuses_a_missing_return_inside_the_fixed_neighborhood(self):
        import trade_replay as tr

        dates = pd.date_range("2025-01-02", periods=61).strftime("%Y-%m-%d")
        train = pd.DataFrame(0.0, index=dates, columns=tr.X)
        train[tr.Y] = pd.array([-200.0] * 61, dtype="Float64")
        query = train[tr.X].iloc[:1]
        run = load(next(EXAMPLES.glob("153_*.py"))).decide
        for bad in (np.nan, pd.NA, np.inf):
            corrupt = train.copy()
            corrupt.at[dates[0], tr.Y] = bad
            with (
                self.subTest(bad=bad),
                self.assertRaisesRegex(ValueError, "all 60 selected neighbors"),
            ):
                run(corrupt, query)
        train.at[dates[-1], tr.Y] = pd.NA  # Tied but outside the chosen 60 dates.
        tail, target = run(train.iloc[::-1], query)
        np.testing.assert_allclose(tail, [-200])
        np.testing.assert_allclose(target, [100 / (200 + tr.HURDLE)])

    def test_fee_stress_bridge_separates_current_fee_and_path_sizing_effects(self):
        rows = load(next(EXAMPLES.glob("161_*.py"))).fee_bridge_case()
        self.assertEqual(rows["Base shares"].tolist(), [100, 99])
        self.assertEqual(rows["Stress-fee shares at base cash"].tolist(), [99, 99])
        self.assertEqual(rows["Stress shares"].tolist(), [99, 98])
        np.testing.assert_allclose(rows["Base starting cash USD"], [10000, 10090.05])
        np.testing.assert_allclose(
            rows["Stress starting cash USD"], [10000, 10069.4485]
        )
        terms = ["Fee-rate effect USD", "Fee sizing effect USD", "Cash-path effect USD"]
        np.testing.assert_allclose(
            rows[terms], [[-19.9, -0.7015, 0], [-19.701, 0, 1.2985]]
        )
        np.testing.assert_allclose(
            rows[terms].sum(axis=1), rows["Net P/L difference USD"]
        )
        np.testing.assert_allclose(
            rows["Net P/L difference USD"].cumsum(), rows["Equity difference USD"]
        )
        self.assertAlmostEqual(rows["Equity difference USD"].iloc[-1], -39.004)

    def test_move_size_bias_audits_outcomes_above_a_frozen_training_cutoff(self):
        train = pd.DataFrame({c: [0.0] * 20 for c in ml.FEATURES})
        train[ml.TARGET] = [-2.0, 2.0] * 10
        train["Outcome date"] = pd.date_range("2024-01-01", periods=20).strftime(
            "%Y-%m-%d"
        )
        test = pd.DataFrame({c: [0.0] * 3 for c in ml.FEATURES})
        test[ml.TARGET] = [0.0, -4.0, 2.0]
        test["Trailing abs %"] = 2.0
        module = load(next(EXAMPLES.glob("134_*.py")))
        with (
            patch.object(ml, "dataset"),
            patch.object(ml, "split", return_value=(train, test)),
            patch.object(module, "RandomForestRegressor") as forest,
        ):
            forest.return_value.predict.return_value = np.repeat(2.0, len(test))
            audit = module.explore(None)
            test[ml.TARGET] = [0.0, -2.0, 2.0]
            quiet = module.explore(None)
        self.assertTrue(audit["Last training outcome"].eq("2024-01-20").all())
        self.assertTrue(audit["Large move cutoff %"].eq(2).all())
        self.assertTrue(audit["Large moves N"].eq(1).all())
        self.assertTrue(audit["Bias pp"].eq(0).all())
        self.assertTrue(audit["Large move bias pp"].eq(-2).all())
        self.assertTrue(audit["Large move MAE pp"].eq(2).all())
        self.assertTrue(quiet["Large move cutoff %"].eq(2).all())
        self.assertTrue(quiet["Large moves N"].eq(0).all())
        self.assertTrue(
            quiet[["Large move bias pp", "Large move MAE pp"]].isna().all().all()
        )

    def test_pooled_brier_skill_is_not_an_average_of_fold_ratios(self):
        module = load(next(EXAMPLES.glob("136_*.py")))
        folds = pd.DataFrame(
            {
                "Test N": [63, 1],
                "Model Brier": [0.16, 0.72],
                "Baseline Brier": [0.20, 0.40],
                "First test close": ["2024-01-01", "2024-03-27"],
                "Last test close": ["2024-03-26", "2024-03-27"],
                "Last outcome": ["2024-03-27", "2024-03-28"],
            }
        )
        score = module.pooled_score(folds)
        average_skill = 100 * (
            1 - (folds["Model Brier"] / folds["Baseline Brier"]).mean()
        )
        self.assertEqual(score["Test N"], 64)
        self.assertAlmostEqual(score["Skill %"], 100 * (1 - 10.8 / 13))
        self.assertAlmostEqual(average_skill, -30)
        self.assertTrue(
            pd.isna(
                module.pooled_score(folds.assign(**{"Baseline Brier": 0}))["Skill %"]
            )
        )

    def test_calibration_gap_can_hide_different_brier_losses_and_empty_bands(self):
        run = load(next(EXAMPLES.glob("133_*.py"))).reliability
        dates = pd.date_range("2024-01-01", periods=2).strftime("%Y-%m-%d")
        prob = pd.Series([0.46, 0.54], index=dates)
        good = run(prob, pd.Series([0, 1], index=dates)).set_index("Band")
        bad = run(prob, pd.Series([1, 0], index=dates)).set_index("Band")
        for rows, loss in ((good, 0.2116), (bad, 0.2916)):
            self.assertEqual(rows["Days"].tolist(), [0, 2, 0])
            self.assertAlmostEqual(rows.at["45–55%", "Forecast less observed pp"], 0)
            self.assertAlmostEqual(rows.at["45–55%", "Mean Brier loss"], loss)
            self.assertTrue(pd.isna(rows.at["0–45%", "Mean Brier loss"]))
            self.assertEqual(rows.at["55–100%", "Overall Brier contribution"], 0)
            self.assertAlmostEqual(rows["Overall Brier contribution"].sum(), loss)
        extra = pd.Series([0.45, 0.46, 0.55], index=[*dates, "2024-01-03"])
        y = pd.Series([0, 1, 0], index=extra.index)
        table = run(extra, y)
        self.assertEqual(table["Days"].tolist(), [1, 2, 0])
        self.assertAlmostEqual(
            table["Overall Brier contribution"].sum(), (extra - y).pow(2).mean()
        )
        with self.assertRaisesRegex(ValueError, "matching"):
            run(extra, y.iloc[::-1])

    def test_next_close_changes_label_but_not_query_features_or_neighbors(self):
        f = prices()
        rows = ml.dataset(f)
        train, test = ml.split(rows)
        date = test.index[0]
        self.assertLess(train["Outcome date"].max(), date)
        self.assertEqual(rows.index[0], f.Date.iloc[20])
        self.assertEqual(rows.index[-1], f.Date.iloc[-2])
        changed = f.copy()
        changed.loc[f.Date == test["Outcome date"].iloc[0], "SPY"] *= 2
        other = ml.dataset(changed)
        pd.testing.assert_frame_equal(
            rows.loc[:date, ml.FEATURES], other.loc[:date, ml.FEATURES]
        )
        self.assertNotEqual(rows.at[date, ml.TARGET], other.at[date, ml.TARGET])
        a, b = explore(106, f), explore(106, changed)
        pd.testing.assert_frame_equal(
            a.drop(columns="Query realized %"), b.drop(columns="Query realized %")
        )
        self.assertAlmostEqual(a["Forecast %"].iloc[0], a["Next SPY %"].mean())

    def test_return_and_absolute_move_have_different_targets(self):
        f = prices(180)
        f["SPY"] = 100 * (1 + np.resize([0.01, -0.01], len(f))).cumprod()
        ridge = explore(107, f).set_index("Forecast")
        self.assertAlmostEqual(ridge.at["Zero", "MAE pp"], 1)
        self.assertAlmostEqual(ridge.at["Zero", "RMSE pp"], 1)
        self.assertLess(ridge.at["Ridge", "MAE pp"], 0.2)
        forest = explore(109, f)
        np.testing.assert_allclose(forest["Mean predicted %"], 1, atol=1e-10)
        np.testing.assert_allclose(forest["MAE pp"], 0, atol=1e-10)

    def test_calibration_can_match_with_or_without_resolution(self):
        lab = load(next(EXAMPLES.glob("133_*.py")))
        case = lab.resolution_case()
        self.assertEqual(case["Occupied bands"].tolist(), [1, 2])
        self.assertEqual(case["Largest calibration gap pp"].tolist(), [0, 0])
        self.assertEqual(case["Brier loss"].tolist(), [0.25, 0.1875])
        self.assertEqual(case["Grouped resolution"].tolist(), [0, 0.0625])
        test = lab.reliability(pd.Series([0, 0.45, 0.55, 1.0]), pd.Series([0, 1, 0, 1]))
        self.assertEqual(test["Days"].tolist(), [2, 1, 1])
        with self.assertRaisesRegex(ValueError, "dated probabilities"):
            lab.reliability(
                pd.Series([0.5], index=[None]), pd.Series([1], index=[None])
            )

    def test_validation_gate_tie_is_not_evidence_of_filled_trades(self):
        module = load(next(EXAMPLES.glob("158_*.py")))
        audit = module.gate_tie_case()
        np.testing.assert_allclose(audit["Gate %"], [48, 52, 56])
        self.assertEqual(audit["Accepted signals"].tolist(), [3, 2, 1])
        self.assertEqual(audit["Fills"].tolist(), [0, 0, 0])
        self.assertEqual(audit["Ending equity USD"].tolist(), [10_000] * 3)
        self.assertEqual(audit["Selected"].tolist(), [True, False, False])
        self.assertEqual(audit["Illustrative holdout shares"].tolist(), [97, 0, 0])

    def test_two_stage_sizing_keeps_acceptance_separate_from_fills(self):
        module = load(next(EXAMPLES.glob("160_*.py")))
        case = module.sizing_case()
        self.assertEqual(case["Accepted"].tolist(), [True, True, True, False])
        self.assertEqual(case["Sized allocation %"].tolist(), [50, 25, 50, 0])
        self.assertEqual(case["Sized shares"].tolist(), [48, 24, 0, 0])
        self.assertEqual(case["Full shares"].tolist(), [97, 95, 0, 0])
        np.testing.assert_allclose(case["Sized net USD"], [-148.728, 117.54, 0, 0])
        np.testing.assert_allclose(case["Full net USD"], [-300.5545, 465.2625, 0, 0])

    def test_weighted_ridge_is_invariant_only_when_alpha_is_rescaled_too(self):
        module = load(next(EXAMPLES.glob("159_*.py")))
        audit = module.weight_scale_case()
        self.assertEqual(audit["Total weight"].tolist(), [4, 1, 1])
        self.assertEqual(audit["Alpha per weight"].tolist(), [6.25, 25, 6.25])
        np.testing.assert_allclose(audit[module.SCORE], [400 / 29, 100 / 26, 400 / 29])
        self.assertEqual(audit["Order"].tolist(), [True, False, True])
        totals = [module.decay_weights(252, h).sum() for h in (126, 252)]
        np.testing.assert_allclose(totals, [136.71002518684, 182.02968975966])

    def test_fixed_rare_state_order_depends_on_one_training_payoff(self):
        module = load(next(EXAMPLES.glob("155_*.py")))
        audit = module.state_case()
        self.assertEqual(audit["Training rows"].tolist(), [4, 3, 3, 3, 3])
        np.testing.assert_allclose(
            audit[module.SCORE], [15, 70 / 3, 70 / 3, 70 / 3, -10]
        )
        self.assertEqual(audit["Order"].tolist(), [True, True, True, True, False])

    def test_state_policy_withholds_collapsed_feature_groups(self):
        module = load(next(EXAMPLES.glob("155_*.py")))
        tr = module.tr
        train = pd.DataFrame(1.0, index=range(252), columns=tr.X)
        train[tr.Y] = 20.0
        query = train[tr.X].iloc[:1].copy()
        with self.assertRaisesRegex(
            ValueError, "three distinct training feature vectors"
        ):
            module.decide(train, query)

        train["Vol bp"] = np.repeat([1.0, 2.0, 3.0], 84)
        train[tr.Y] = np.repeat([20.0, -5.0, -10.0], 84)
        queries = train[tr.X].iloc[[0, 84, 168]]
        scores, orders = module.decide(train, queries)
        np.testing.assert_allclose(scores, [20.0, -5.0, -10.0])
        self.assertEqual(orders.tolist(), [True, False, False])

    def test_frozen_isolation_cutoff_is_not_a_holdout_quota(self):
        module = load(next(EXAMPLES.glob("154_*.py")))
        audit = module.shift_case()
        frozen, quota = (
            audit["Frozen cutoff admitted"],
            audit["Retrospective quota admitted"],
        )
        self.assertEqual((~audit["Training admitted"]).sum(), 1)
        self.assertEqual((~frozen).sum(), 6)
        self.assertEqual((~quota).sum(), 1)
        self.assertEqual((quota & ~frozen).sum(), 5)
        self.assertEqual(frozen.loc[audit["Later score"].eq(0)].tolist(), [True])

    def test_higher_residual_quantile_jumps_on_a_small_calibration_tape(self):
        module = load(next(EXAMPLES.glob("152_*.py")))
        audit = module.buffer_case()
        self.assertEqual(audit["Buffer bp"].tolist(), [50, 90])
        self.assertEqual(audit["Buffered return bp"].tolist(), [-35, -75])
        np.testing.assert_allclose(
            audit["Allocation %"], [100, 7500 / (75 + module.tr.HURDLE)]
        )
        self.assertEqual(module.residual_buffer([-20, -10], 0.95), 0)
        self.assertEqual(
            module.residual_buffer([10, 20], 0.90),
            module.residual_buffer([10, 20], 0.95),
        )

    def test_break_even_probability_depends_on_payoff_and_fees(self):
        module = load(next(EXAMPLES.glob("150_*.py")))
        case = module.payoff_case()
        self.assertEqual(case["Up probability %"].tolist(), [75, 75])
        self.assertEqual(case["Expected gross bp"].tolist(), [15, 0])
        np.testing.assert_allclose(
            case["Break-even probability %"], [70.00500250125, 87.50625312656]
        )
        self.assertEqual(case["Order"].tolist(), [True, False])

    def test_rank_preserving_rescaling_changes_probability_loss_and_decisions(self):
        module = load(next(EXAMPLES.glob("149_*.py")))
        case = module.ranking_case()
        np.testing.assert_allclose(case["ROC AUC"], [2 / 3] * 3)
        np.testing.assert_allclose(
            case["Brier loss"], [0.22416666666666667, 0.2607, 0.2607]
        )
        self.assertEqual(case["Cutoff %"].tolist(), [50, 50, 30])
        self.assertEqual(
            case["Selected sessions"].tolist(), ["4, 5, 6", "6", "4, 5, 6"]
        )

    def test_boosting_stages_use_the_same_fit_and_can_cross_costs(self):
        lab = load(next(EXAMPLES.glob("144_*.py")))
        case = lab.stage_case().set_index("Stage")
        self.assertFalse(case["Low order"].any())
        self.assertEqual(case.index[case["High order"]][0], 35)
        self.assertFalse(case.loc[30, "High order"])
        self.assertTrue(case.loc[60, "High order"])
        for stage in (1, 30, 35, 60):
            self.assertAlmostEqual(
                case.loc[stage, "High forecast bp"], 11 - 4 * 0.96**stage
            )

    def test_ridge_copies_reduce_effective_shrinkage_without_adding_information(self):
        module = load(next(EXAMPLES.glob("132_*.py")))
        rows = module.duplicate_case()
        self.assertEqual(rows["Alpha"].tolist(), [4, 4, 8])
        np.testing.assert_allclose(rows["First slope"], [1, 2 / 3, 0.5])
        self.assertTrue(pd.isna(rows.loc[0, "Copy slope"]))
        np.testing.assert_allclose(rows["Copy slope"].iloc[1:], [2 / 3, 0.5])
        np.testing.assert_allclose(rows["Combined slope"], [1, 4 / 3, 1])
        np.testing.assert_allclose(rows["Prediction at -1"], [-1, -4 / 3, -1])
        np.testing.assert_allclose(rows["Prediction at +1"], [1, 4 / 3, 1])
        np.testing.assert_allclose(rows["Holdout MSE"], [1, 4 / 9, 1])

    def test_ridge_paired_interval_handles_short_and_constant_differences(self):
        lab107 = load(next(EXAMPLES.glob("132_*.py")))
        short = lab107.paired_gain(np.ones(49))
        self.assertEqual(short["Ridge MSE gain pp²"], 1)
        self.assertEqual(short["Complete 5-session blocks"], 9)
        self.assertTrue(np.isnan(short["Gain 95% low pp²"]))
        self.assertTrue(np.isnan(short["Gain 95% high pp²"]))
        for gain, expected in (
            (1, "Interval above zero"),
            (-1, "Interval below zero"),
            (0, "Inconclusive (includes zero)"),
        ):
            with self.subTest(gain=gain):
                result = lab107.paired_gain(np.full(50, gain))
                self.assertEqual(result["Gain 95% low pp²"], gain)
                self.assertEqual(result["Gain 95% high pp²"], gain)
                self.assertEqual(result["Paired comparison"], expected)

    def test_ridge_pairs_both_baselines_on_the_same_holdout(self):
        short = explore(107, prices(180)).set_index("Forecast")
        self.assertTrue(short["Gain 95% low pp²"].isna().all())
        self.assertTrue(
            short.loc[["Zero", "Training mean"], "Ridge MSE gain pp²"].notna().all()
        )
        x = explore(107, prices()).set_index("Forecast")
        ridge_mse = x.at["Ridge", "RMSE pp"] ** 2
        for baseline in ("Zero", "Training mean"):
            self.assertAlmostEqual(
                x.at[baseline, "Ridge MSE gain pp²"],
                x.at[baseline, "RMSE pp"] ** 2 - ridge_mse,
            )
            self.assertEqual(
                x.at[baseline, "Complete 5-session blocks"],
                x.at[baseline, "Test N"] // 5,
            )
            self.assertTrue(np.isfinite(x.at[baseline, "Gain 95% low pp²"]))
        self.assertTrue(pd.isna(x.at["Ridge", "Ridge MSE gain pp²"]))

    def test_pca_can_discard_the_only_predictive_direction(self):
        module = load(next(EXAMPLES.glob("156_*.py")))
        report = module.variance_case()
        reduced = report.loc[report["Components"].eq(3)]
        full = report.loc[report["Components"].eq(6)]
        self.assertEqual(reduced["Fictional return bp"].tolist(), [-60, 60])
        self.assertEqual(full["Fictional return bp"].tolist(), [-60, 60])
        self.assertTrue(reduced["Training variance kept %"].gt(95).all())
        np.testing.assert_allclose(full["Training variance kept %"], 100)
        np.testing.assert_allclose(reduced[module.SCORE], 0, atol=1e-10)
        self.assertEqual(reduced["Order"].tolist(), [False, False])
        self.assertEqual(full["Order"].tolist(), [False, True])
        self.assertTrue(
            (
                full["Absolute error bp"].to_numpy()
                < reduced["Absolute error bp"].to_numpy()
            ).all()
        )

    def test_calibration_counts_flats_as_non_up_and_empty_bins_as_unknown(self):
        f = prices(120)
        f["SPY"] = np.resize([100.0, 100.0, 110.0], len(f))
        _, test = ml.split(ml.dataset(f))
        with patch.object(
            ml, "up_probability", return_value=pd.Series(0.55, index=test.index)
        ):
            out = explore(108, f)
        self.assertEqual(out["Days"].tolist(), [0, len(test), 0])
        self.assertTrue(out.loc[[0, 2], "Observed up %"].isna().all())
        self.assertAlmostEqual(
            out.loc[1, "Observed up %"], 100 * (test[ml.TARGET] > 0).mean()
        )
        with self.assertRaisesRegex(ValueError, "both up and non-up"):
            ml.up_probability(test.assign(**{ml.TARGET: 0}), test)

    def test_clustering_learns_centers_from_earlier_prices_only(self):
        f = prices()
        _, test = ml.split(ml.dataset(f))
        changed = f.copy()
        changed.loc[f.Date >= test.index[0], "TLT"] *= 1.7
        a, b = explore(110, f), explore(110, changed)
        self.assertTrue(a["Center daily vol %"].is_monotonic_increasing)
        pd.testing.assert_frame_equal(
            a[["Center daily vol %", "Center TLT 5d %", "Train N"]],
            b[["Center daily vol %", "Center TLT 5d %", "Train N"]],
        )
        self.assertEqual(a["Test N"].sum(), len(test))

    def test_walkforward_rejects_a_missing_scheduled_outcome_before_labeling(self):
        run = load(next(EXAMPLES.glob("136_*.py"))).explore
        # A declared closure is absent from both the fixture and the schedule.
        f = prices(420).drop(index=40).reset_index(drop=True)
        before, missing, after = f.Date.iloc[299:302]
        f.loc[299:301, "SPY"] = [100, 99, 102]
        incomplete = f.drop(index=300)
        scheduled = ml.dataset(f).loc[before]
        observed = ml.dataset(incomplete).loc[before]
        self.assertEqual(
            (scheduled["Outcome date"], observed["Outcome date"]), (missing, after)
        )
        self.assertAlmostEqual(scheduled[ml.TARGET], -1)
        self.assertAlmostEqual(observed[ml.TARGET], 2)
        with patch.object(ml, "dataset") as make_labels:
            with self.assertRaisesRegex(ValueError, f"1 missing: {missing}"):
                run(incomplete, expected_sessions=f.Date)
            make_labels.assert_not_called()
        pd.testing.assert_frame_equal(
            run(f, expected_sessions=f.Date), run(f), check_exact=True
        )

    def test_walkforward_covers_each_test_date_once_and_uses_fold_base_rate(self):
        f = prices(420)
        rows = ml.dataset(f)
        audit = explore(111, f)
        folds, pooled = audit.iloc[:-1], audit.iloc[-1]
        self.assertEqual(pooled["Fold"], "Pooled")
        self.assertEqual(pooled["Test N"], len(rows) - 252)
        self.assertEqual(pooled["First test close"], rows.index[252])
        self.assertEqual(pooled["Last outcome"], rows["Outcome date"].iloc[-1])
        self.assertTrue(pd.isna(pooled["Last training outcome"]))
        self.assertTrue(pd.isna(pooled["Training up %"]))
        for name in ("Model Brier", "Baseline Brier"):
            self.assertAlmostEqual(
                pooled[name], np.average(folds[name], weights=folds["Test N"])
            )
        used = []
        for fold in folds.to_dict("records"):
            earlier = rows[rows["Outcome date"] < fold["First test close"]]
            later = rows.loc[fold["First test close"] : fold["Last test close"]]
            self.assertEqual(fold["Train N"], len(earlier))
            self.assertEqual(fold["Test N"], len(later))
            self.assertEqual(
                fold["Last training outcome"], earlier["Outcome date"].max()
            )
            p = (earlier[ml.TARGET] > 0).mean()
            self.assertAlmostEqual(
                fold["Baseline Brier"],
                ((p - (later[ml.TARGET] > 0).astype(float)) ** 2).mean(),
            )
            self.assertAlmostEqual(
                fold["Skill %"],
                100 * (1 - fold["Model Brier"] / fold["Baseline Brier"]),
            )
            used.extend(later.index)
        self.assertEqual(used, rows.index[252:].tolist())
        changed = f.copy()
        changed.loc[changed.index[-1], "SPY"] *= 2
        pd.testing.assert_frame_equal(folds.iloc[:-1], explore(111, changed).iloc[:-2])
