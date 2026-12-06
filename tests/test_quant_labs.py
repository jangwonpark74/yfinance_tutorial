"""Counterexamples for the advanced curriculum; no network or hard-coded quotes."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
import quant_input as q
from test_course import EXAMPLES, load, original_example


def lesson(n):
    return load(original_example(n))


def panel(values):
    return pd.DataFrame(values).assign(
        Date=lambda f: pd.date_range("2024-01-01", periods=len(f)).strftime("%Y-%m-%d")
    )


class QuantLabs(unittest.TestCase):
    def test_standalone_winner_can_lose_once_performance_windows_are_matched(self):
        lab = lesson(50)
        marks, eligible = lab.window_case()
        coverage, standalone, matched = lab.window_audit(marks, eligible, 2020)
        self.assertEqual(
            coverage, {"Strategy": (2019, 2020), "Benchmark": (2022, 2022)}
        )
        self.assertAlmostEqual(standalone["Strategy"]["total %"]["Strategy"], 52.7696)
        self.assertGreater(standalone["Strategy"]["CAGR %"]["Strategy"], 8)
        self.assertEqual(
            (matched["base"], matched["first return through"], matched["through"]),
            (2022, 2023, 2024),
        )
        np.testing.assert_allclose(matched["rebased"].iloc[0], [100, 100])
        np.testing.assert_allclose(matched["total %"], [6.09, 16.64])
        np.testing.assert_allclose(matched["CAGR %"], [3, 8])
        marks.loc[2020, "Strategy"] = 10
        self.assertEqual(lab.window_audit(marks, eligible, 2023)[0], coverage)
        pd.testing.assert_frame_equal(
            lab.window_audit(marks, eligible, 2020)[2]["rebased"], matched["rebased"]
        )
        self.assertIsNone(lab.window_audit(marks, eligible, 2024)[2])
        self.assertIsNone(lab.window_audit(marks.drop(index=2023), eligible, 2020)[2])

    def test_matched_year_end_windows_do_not_truncate_fractional_dates(self):
        run = lesson(50)
        marks, eligible = run.window_case()
        malformed = marks.set_axis([2019, 2020, 2021, 2022, 2023, 2023.5])
        with self.assertRaisesRegex(ValueError, "whole calendar years"):
            run.window_audit(malformed, eligible, 2020)
        with self.assertRaisesRegex(ValueError, "whole calendar years"):
            run.year_end_summary(malformed.iloc[-2:])
        with self.assertRaisesRegex(ValueError, "whole calendar years"):
            run.window_audit(marks, eligible, 2020.5)
        with self.assertRaisesRegex(ValueError, "whole calendar years"):
            run.window_audit(marks, {**eligible, "Strategy": 2020.5}, 2020)
        with self.assertRaisesRegex(ValueError, "one valuation per year"):
            run.window_audit(
                marks.set_axis([2019, 2020, 2021, 2022, 2023, 2023.0]), eligible, 2020
            )
        normalized = run.window_audit(
            marks.set_axis(marks.index.astype(float)), eligible, 2020
        )[2]
        regular = run.window_audit(marks, eligible, 2020)[2]
        pd.testing.assert_frame_equal(
            normalized["rebased"], regular["rebased"], check_exact=True
        )

    def test_selloff_requires_an_actual_loss_even_with_a_positive_threshold(self):
        moves = [0.01] * 60 + [0.005, 0.0, -0.02] + [0.01] * 6
        frame = panel({"SPY": 100 * np.r_[1, np.cumprod(1 + np.array(moves))]})
        run = lesson(89).explore
        rows = run(frame)
        self.assertEqual(rows["Event"].tolist(), [frame.at[63, "Date"]])
        self.assertEqual(rows["Entry"].tolist(), [frame.at[64, "Date"]])
        self.assertEqual(rows["Exit"].tolist(), [frame.at[69, "Date"]])
        self.assertAlmostEqual(rows.at[0, "Prior threshold %"], 1)
        self.assertAlmostEqual(rows.at[0, "Trigger %"], -2)
        self.assertEqual(rows.at[0, "Completed triggers"], 1)
        self.assertEqual(rows.at[0, "Excluded by spacing"], 0)

        no_selloff = frame.copy()
        rising = [0.01] * 60 + [0.005, 0.0, 0.005] + [0.01] * 6
        no_selloff["SPY"] = 100 * np.r_[1, np.cumprod(1 + np.array(rising))]
        audit = run(no_selloff).iloc[0]
        self.assertEqual(
            audit[
                ["Completed triggers", "Retained after spacing", "Incomplete triggers"]
            ].tolist(),
            [0, 0, 0],
        )
        self.assertTrue(
            audit[["Event", "Entry", "Exit", "Trigger %", "Forward %"]].isna().all()
        )
        pending = run(frame.iloc[:64]).iloc[0]
        self.assertEqual(pending["Completed triggers"], 0)
        self.assertEqual(pending["Incomplete triggers"], 1)
        self.assertTrue(pending[["Event", "Entry", "Exit", "Forward %"]].isna().all())
        with self.assertRaisesRegex(ValueError, "60 prior returns"):
            run(frame.iloc[:61])
        case = lesson(89).completion_case()
        np.testing.assert_allclose(case["Forward %"], [np.nan, np.nan, 5.0])

    def test_canary_net_and_gross_cutoffs_are_equivalent_at_exact_month_ends(self):
        from fractions import Fraction

        lab = lesson(81)
        tape = lab.canary_fixture()
        result = lab.canary_gate(tape, "2024-12")
        months, rows, original, alternate = result
        self.assertEqual(
            months, ["2024-12", "2024-11", "2024-09", "2024-06", "2023-12"]
        )
        self.assertEqual((original, alternate), ("Defensive", "Offensive"))
        self.assertEqual(
            rows[0], ("A", Fraction(-17, 1900), Fraction(1883, 100), Fraction(1, 500))
        )
        self.assertTrue(all((r[1] > 0) == (r[2] > 19) for r in rows))
        tape["A"]["2025-01"] = 10000
        self.assertEqual(lab.canary_gate(tape, "2024-12"), result)
        del tape["A"]["2024-09"]
        tape["A"]["2024-08"] = 100
        self.assertEqual(lab.canary_gate(tape, "2024-12")[2:], ("Withheld", "Withheld"))
        flat = lab.canary_gate({"Flat": dict.fromkeys(months, 100)}, "2024-12")
        self.assertEqual(flat[1], [("Flat", 0, 19, 0)])
        self.assertEqual(flat[2:], ("Defensive", "Defensive"))

    def test_first_touch_is_not_identified_by_same_bar_extremes(self):
        lab = lesson(93)
        a, b = (100, 103, 97, 101), (100, 97, 103, 101)
        self.assertEqual(lab.ohlc(a), lab.ohlc(b))
        follow = (101, 103, 101)
        for tape, expected in ((a, "target first"), (b, "stop first")):
            bars = tuple(map(lab.ohlc, (tape, follow)))
            self.assertEqual(lab.first_touch(bars, 98, 102, 2), ("ambiguous", 1))
            self.assertEqual(
                lab.first_touch((tape, follow), 98, 102, 2, ordered=True), (expected, 1)
            )
        quiet = (100, 101, 99, 100)
        self.assertEqual(lab.first_touch((quiet,), 98, 102, 2), ("pending", None))
        self.assertEqual(lab.first_touch((quiet, quiet), 98, 102, 2), ("expired", 2))
        exact_stop = (100, 101, 98, 100)
        self.assertEqual(lab.first_touch((exact_stop,), 98, 102, 2), ("stop first", 1))
        gap = (103, 104, 97, 100)
        self.assertEqual(lab.first_touch((quiet, gap), 98, 102, 2), ("target first", 2))
        self.assertEqual(lab.first_touch((quiet, gap), 98, 102, 1), ("expired", 1))

    def test_first_touch_cannot_infer_no_crossing_from_missing_prices(self):
        run = lesson(93).first_touch
        quiet = (100, 101, 99, 100)
        for incomplete in (
            (100, np.nan, 99, 100),
            (100, pd.NA, 97, 100),
            (100, 101, 99, 102),
        ):
            with self.subTest(incomplete=incomplete):
                with self.assertRaisesRegex(
                    ValueError, "bar 1: need complete, consistent OHLC"
                ):
                    run((incomplete,), 98, 102, 1)
                self.assertEqual(run((quiet, incomplete), 98, 102, 1), ("expired", 1))
                with self.assertRaisesRegex(ValueError, "bar 2:"):
                    run((quiet, incomplete), 98, 102, 2)

        hit = (100, 102, 99, 100)
        self.assertEqual(
            run((hit, (100, np.nan, 99, 100)), 98, 102, 2), ("target first", 1)
        )
        with self.assertRaisesRegex(ValueError, "bar 1: invalid ordered price"):
            run(((100, np.nan, 103),), 98, 102, 1, ordered=True)
        with self.assertRaisesRegex(ValueError, "bar 1: no ordered observations"):
            run(((),), 98, 102, 1, ordered=True)
        self.assertEqual(
            run(((100, 103, np.nan),), 98, 102, 1, ordered=True), ("target first", 1)
        )

    def test_shock_cannot_change_prior_zscore_baseline_but_changes_self_included_scale(
        self,
    ):
        prior = np.tile([1 / 16, -1 / 16], 10)
        cases = []
        for move in (-1 / 16, -1 / 2):
            prices = 100 * np.r_[1, np.cumprod(1 + np.r_[prior, move])]
            frame = panel({"SPY": prices})
            rows = lesson(83).explore(frame.iloc[::-1])
            cases.append(rows.iloc[-1])
            self.assertTrue(pd.isna(rows.iloc[-2]["Self-included z score"]))
            self.assertTrue(pd.isna(rows.iloc[-2]["Prior reference end"]))
        ordinary, shock = cases
        for column in ("Prior reference end", "Prior mean %", "Prior SD %"):
            self.assertEqual(shock[column], ordinary[column])
        self.assertEqual(shock["Prior reference end"], frame.iloc[-2]["Date"])
        self.assertAlmostEqual(shock["Prior mean %"], 0)
        self.assertAlmostEqual(shock["Z score"], -8 * np.sqrt(19 / 20))
        inclusive = np.r_[prior[1:], -1 / 2]
        self.assertAlmostEqual(
            shock["Self-included z score"],
            (-1 / 2 - inclusive.mean()) / inclusive.std(ddof=1),
        )
        self.assertLess(abs(shock["Self-included z score"]), abs(shock["Z score"]))

        flat = panel({"SPY": [100.0] * 21 + [50.0]})
        last = lesson(83).explore(flat).iloc[-1]
        self.assertEqual(last["Prior SD %"], 0)
        self.assertTrue(pd.isna(last["Z score"]))
        self.assertAlmostEqual(last["Self-included z score"], -19 / np.sqrt(20))

    def test_forecast_holdout_keeps_training_benchmark_when_centered_r2_is_undefined(
        self,
    ):
        prices = [100, 125] * 5 + [125 * 2.0**i for i in range(1, 9)]
        sample = panel({"SPY": prices})
        rows = lesson(91).explore(sample.iloc[::-1]).set_index("Split")
        holdout = rows.loc["Test"]
        self.assertEqual(holdout["Fit cutoff"], sample.iloc[9]["Date"])
        self.assertEqual(holdout["Outcome start"], sample.iloc[10]["Date"])
        self.assertEqual(holdout["Outcome end"], sample.iloc[-1]["Date"])
        self.assertEqual(holdout["N"], 8)
        self.assertAlmostEqual(holdout["Frozen benchmark bp"], 250)
        self.assertAlmostEqual(holdout["Baseline RMSE bp"], 9750)
        self.assertLess(holdout["Relative R2"], 0)
        self.assertTrue(pd.isna(holdout["Hindsight-centered R2"]))
        self.assertAlmostEqual(
            rows.at["Train", "Relative R2"], rows.at["Train", "Hindsight-centered R2"]
        )

    def test_forecast_holdout_does_not_turn_mean_roundoff_into_explained_variance(self):
        run = lesson(91).explore
        # Three identical 2/3 price ratios: averaging their returns rounds off the mark.
        constant_test = [100, 90, 110, 27, 18, 12, 8]
        holdout = run(panel({"SPY": constant_test})).set_index("Split").loc["Test"]
        self.assertTrue(pd.isna(holdout["Hindsight-centered R2"]))
        self.assertTrue(np.isfinite(holdout["Relative R2"]))
        tiny_variation = constant_test[:-1] + [8 + 1e-12]
        varied = run(panel({"SPY": tiny_variation})).set_index("Split").loc["Test"]
        self.assertTrue(np.isfinite(varied["Hindsight-centered R2"]))

        # The first lag varies, so the fit still has full rank with constant outcomes.
        constant_train = [100, 81, 54, 36, 24, 25, 27, 23]
        rows = run(panel({"SPY": constant_train})).set_index("Split")
        self.assertEqual(rows.at["Train", "Baseline RMSE bp"], 0)
        self.assertTrue(pd.isna(rows.at["Train", "Relative R2"]))
        self.assertTrue(pd.isna(rows.at["Train", "Hindsight-centered R2"]))
        self.assertTrue(np.isfinite(rows.at["Test", "Relative R2"]))

    def test_leverage_can_hide_a_miss_only_when_outcome_is_in_fit(self):
        past_only, hindsight = [row for _, row in lesson(91).leverage_case().iterrows()]
        self.assertFalse(past_only["Saw last outcome?"])
        self.assertTrue(hindsight["Saw last outcome?"])
        self.assertEqual(past_only["Actual bp"], hindsight["Actual bp"])
        self.assertAlmostEqual(past_only["Prediction bp"], 0)
        self.assertAlmostEqual(past_only["Actual minus prediction bp"], 100)
        self.assertTrue(pd.isna(past_only["In-fit leverage"]))
        self.assertAlmostEqual(hindsight["Actual minus prediction bp"], 600 / 251)
        self.assertAlmostEqual(hindsight["In-fit leverage"], 245 / 251)
        self.assertAlmostEqual(
            hindsight["Deletion error bp"], past_only["Actual minus prediction bp"]
        )

    def test_factor_attribution_changes_with_basis_but_fitted_returns_do_not(self):
        market = np.array([1, 1, 1, 1, -1, -1, -1, -1]) / 32 + 1 / 64
        bonds = np.array([1, 1, -1, -1] * 2) / 32 + 1 / 128
        gold = np.array([1, -1] * 4) / 64
        asset = 1 / 128 + 1.25 * market + 0.75 * bonds - 0.5 * gold
        frame = panel(
            {
                ticker: 100 * np.r_[1, np.cumprod(1 + moves)]
                for ticker, moves in zip(
                    ("SPY", "TLT", "GLD", "QQQ"), (market, bonds, gold, asset)
                )
            }
        )
        run = lesson(90).explore
        rows = run(frame.iloc[::-1]).set_index("Term")
        np.testing.assert_allclose(rows["Coefficient"], [1 / 128, 1.25, 0.75, -0.5])
        np.testing.assert_allclose(
            rows["Alternate coefficient"], [1 / 128, 1.25, 2.0, -0.5]
        )
        self.assertEqual(rows.at["SPY", "Alternate term"], "SPY minus TLT")
        for name in ("Mean contribution bp", "Alternate contribution bp"):
            self.assertAlmostEqual(rows[name].sum(), 10000 * asset.mean())
        self.assertNotAlmostEqual(
            rows.at["TLT", "Mean contribution bp"],
            rows.at["TLT", "Alternate contribution bp"],
        )
        self.assertAlmostEqual(rows["Max fitted difference bp"].max(), 0, places=9)
        with self.assertRaisesRegex(ValueError, "rank deficient"):
            run(frame.assign(GLD=frame.SPY))

    def test_factor_mean_contributions_are_not_wealth_attribution(self):
        attribution, mean_bp, cumulative_pct = lesson(90).compounding_case()
        self.assertAlmostEqual(attribution["Mean contribution bp"].sum(), mean_bp)
        self.assertAlmostEqual(mean_bp, 250)
        self.assertAlmostEqual(cumulative_pct, 0)

    def test_factor_fit_refuses_unpaired_duplicate_or_missing_returns(self):
        fit = lesson(90).fit_factors
        dates = pd.bdate_range("2025-03-03", periods=3)
        factors = pd.DataFrame({"A": [-0.01, 0, 0.01]}, index=dates)
        response = pd.Series([0.01, 0.03, 0.05], index=dates)
        np.testing.assert_allclose(fit(factors, response)[0], [0.03, 2])
        duplicate = pd.DatetimeIndex([dates[0], dates[0], dates[2]])
        for x, y in (
            (factors, response.iloc[::-1]),
            (factors.set_axis(duplicate), response.set_axis(duplicate)),
            (factors.assign(A=[-0.01, np.inf, 0.01]), response),
            (factors, response.where(response < 0.05)),
        ):
            with self.subTest(factors=x, response=y):
                with self.assertRaisesRegex(ValueError, "same unique dates"):
                    fit(x, y)

    def test_sector_rank_ic_can_reverse_on_the_same_paired_names(self):
        lab = lesson(87)
        data = lab.sector_fixture()
        rows = lab.sector_audit(data).set_index("Scope")
        self.assertAlmostEqual(rows.at["Pooled", "Rank IC"], 19 / 35)
        for sector in ("Sector A", "Sector B"):
            self.assertEqual(rows.at[sector, "Paired names"], 3)
            self.assertAlmostEqual(rows.at[sector, "Rank IC"], -1)
            self.assertAlmostEqual(rows.at[sector, "Top less bottom pp"], -2)
        data.loc[data.Sector.eq("Sector A"), "Score"] = 2
        edited = lab.sector_audit(data.iloc[:-1]).set_index("Scope")
        self.assertTrue(pd.isna(edited.at["Sector A", "Rank IC"]))
        self.assertIn("tied", edited.at["Sector A", "IC status"])
        self.assertTrue(pd.isna(edited.at["Sector B", "Rank IC"]))
        self.assertIn("fewer", edited.at["Sector B", "IC status"])
        self.assertEqual(edited.at["Pooled", "Paired names"], 5)

    def test_sector_rank_ic_requires_every_nullable_score_and_outcome(self):
        module = lesson(87)
        full = module.sector_fixture()
        for column in ("Score", "Forward %"):
            with self.subTest(column=column):
                data = full.astype({column: "Float64"})
                complete = module.sector_audit(data).set_index("Scope")
                self.assertAlmostEqual(complete.at["Sector A", "Rank IC"], -1)
                data.loc[1, column] = pd.NA
                with self.assertRaisesRegex(ValueError, "every frozen asset"):
                    module.sector_audit(data)

    def test_event_audit_distinguishes_spacing_exclusions_from_unfinished_outcomes(
        self,
    ):
        moves = np.zeros(79)
        moves[np.array([61, 62, 63, 67, 75]) - 1] = -0.125
        sample = panel({"SPY": 100 * np.r_[1, np.cumprod(1 + moves)]})
        run = lesson(89).explore
        rows = run(sample.iloc[::-1])
        self.assertEqual(rows["Event"].tolist(), sample.iloc[[61, 67]].Date.tolist())
        self.assertEqual(rows["Entry"].tolist(), sample.iloc[[62, 68]].Date.tolist())
        self.assertEqual(rows["Exit"].tolist(), sample.iloc[[67, 73]].Date.tolist())
        self.assertEqual(
            rows.iloc[0][
                [
                    "Completed triggers",
                    "Retained after spacing",
                    "Excluded by spacing",
                    "Incomplete triggers",
                ]
            ].tolist(),
            [4, 2, 2, 1],
        )
        self.assertAlmostEqual(rows.iloc[0]["Forward %"], 100 * (0.875**2 - 1))
        extended = run(panel({"SPY": sample.SPY.tolist() + [sample.SPY.iloc[-1]] * 2}))
        self.assertEqual(
            extended["Event"].tolist(), sample.iloc[[61, 67, 75]].Date.tolist()
        )
        self.assertEqual(extended.iloc[-1]["Incomplete triggers"], 0)

    def test_volatility_state_window_comparison_freezes_calibration_and_matches_dates(
        self,
    ):
        moves = np.array([0.0625, -0.0625] * 30 + [0.125, -0.125, 0.0, 0.0])
        sample = panel({"SPY": 100 * np.r_[1, np.cumprod(1 + moves)]})
        run = lesson(88).explore
        rows = run(sample.iloc[::-1]).set_index("Prior state")
        self.assertTrue(rows["Calibration end"].eq(sample.iloc[59]["Date"]).all())
        self.assertTrue(rows["Evaluation start"].eq(sample.iloc[60]["Date"]).all())
        self.assertEqual(rows["Transitions"].sum(), 4)
        self.assertEqual(rows["5-observation transitions"].sum(), 4)
        earlier = run(sample.iloc[:-2]).set_index("Prior state")
        threshold_cols = ["20-observation threshold %", "5-observation threshold %"]
        pd.testing.assert_frame_equal(rows[threshold_cols], earlier[threshold_cols])
        flat = run(sample.assign(SPY=100.0)).set_index("Prior state")
        self.assertEqual(flat.at["Low", "Next high %"], 0)
        self.assertTrue(pd.isna(flat.at["High", "5-observation next high %"]))
        with self.assertRaisesRegex(ValueError, "40 calibration"):
            run(sample.iloc[:61])

    def test_rank_ic_can_reverse_when_the_untradeable_pre_entry_move_is_included(self):
        levels = [110, 120, 130, 140]
        jumps = [1.8, 1.4, 1.1, 0.9]
        forward = [0.6, 0.7, 0.8, 0.9]
        sample = panel(
            {
                name: [100] * 21 + [level] + [level * gap] * 5 + [level * gap * end]
                for name, level, gap, end in zip("ABCD", levels, jumps, forward)
            }
        )
        run = lesson(87).explore
        row = run(sample.iloc[::-1]).iloc[0]
        self.assertEqual(
            row[["Signal date", "Entry", "Exit"]].tolist(),
            sample.iloc[[21, 22, 27]].Date.tolist(),
        )
        self.assertEqual(row["Paired assets"], 4)
        self.assertAlmostEqual(row["Median forward %"], -25)
        self.assertAlmostEqual(row["Rank IC"], 1)
        self.assertAlmostEqual(row["Invalid early-start IC"], -1)
        self.assertTrue(
            pd.isna(run(sample.assign(A=100, B=100, C=100, D=100)).iloc[0]["Rank IC"])
        )

    def test_path_efficiency_reconciles_equal_endpoints_and_sign_reversal(self):
        from examples.practice_data import practice_frame

        rows = lesson(86).explore(practice_frame(115).iloc[::-1]).set_index("Asset")
        direct, choppy, reversed_path = [
            rows.loc[k] for k in ("Direct", "Choppy", "Reversed choppy")
        ]
        self.assertAlmostEqual(direct["Signed log move %"], choppy["Signed log move %"])
        self.assertAlmostEqual(direct["Efficiency"], 1)
        self.assertAlmostEqual(choppy["Efficiency"], 1 / 63)
        self.assertAlmostEqual(reversed_path["Efficiency"], choppy["Efficiency"])
        self.assertAlmostEqual(
            reversed_path["Signed log move %"], -choppy["Signed log move %"]
        )
        self.assertAlmostEqual(
            reversed_path["Up log distance %"], choppy["Down log distance %"]
        )
        self.assertAlmostEqual(
            choppy["Canceled log distance %"], 2 * choppy["Down log distance %"]
        )

    def test_breakout_memory_survives_the_entry_flag_and_keeps_the_same_delay(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(114)
        rows = lesson(85).explore(frame.iloc[::-1])
        self.assertEqual(rows.at[20, "Prior entry high"], 100)
        self.assertEqual(rows.at[20, "Close event"], "Entry-channel break")
        self.assertEqual(rows.at[20, "Held for interval"], 0)
        self.assertEqual(rows.at[21, "Close event"], "Carry")
        self.assertEqual(rows.at[22, "Held decision close"], frame.at[20, "Date"])
        self.assertEqual(rows.at[22, "One-shot held"], 1)
        self.assertEqual(rows.at[23, "One-shot held"], 0)
        self.assertTrue(rows.at[23, "Continued exposure missed"])
        self.assertEqual(rows.at[24, "Close event"], "Exit-channel break")
        self.assertEqual(rows.at[24, "Held for interval"], 1)
        self.assertEqual(rows.at[25, "Close event"], "Carry")
        self.assertEqual(rows.at[26, "Held for interval"], 0)
        self.assertEqual(rows["Continued exposure missed"].sum(), 3)

    def test_block_placebo_counts_equal_magnitude_draws_in_both_directions(self):
        rng = np.random.default_rng(5)
        tail = 100 * np.cumprod(1 + rng.uniform(0, 0.02, 20))
        prices = np.r_[np.linspace(80, 100, 51), tail]
        rows = lesson(94).explore(panel({"SPY": prices})).set_index("Statistic")
        self.assertEqual(rows.at["Observed", "Blocks"], 2)

        # Both blocks are positive, so only all-positive and all-negative
        # sign draws can be as extreme as the observed total.
        signs = np.random.default_rng(94).choice([-1, 1], size=(2000, 2))
        tied = np.count_nonzero(signs[:, 0] == signs[:, 1])
        self.assertEqual(tied, 1053)
        self.assertAlmostEqual(rows.at["Observed", "Two-sided p"], (1 + tied) / 2001)

    def test_breakout_history_can_differ_after_prices_and_channels_converge(self):
        rows = lesson(85).memory_case()
        self.assertEqual(rows["Initial ceiling"].tolist(), [100, 120])
        self.assertEqual(rows["Broke out at 110"].tolist(), [True, False])
        self.assertEqual(rows["Final close"].tolist(), [109.5, 109.5])
        self.assertEqual(rows["Final entry ceiling"].tolist(), [110, 110])
        self.assertEqual(rows["Final exit floor"].tolist(), [109, 109])
        self.assertEqual(rows["Final close event"].tolist(), ["Carry", "Carry"])
        self.assertEqual(rows["Final decision"].tolist(), ["Invested", "Cash"])

    def test_trend_delay_ledger_keeps_each_disagreement_and_prior_signal_dates(self):
        sample = panel({"SPY": [100] * 50 + [110, 121, 99, 90, 89]})
        run = lesson(84).explore
        rows = run(sample.iloc[::-1]).set_index("Date")
        first = rows.loc[sample.iloc[51]["Date"]]
        self.assertEqual(first["Idealized signal close"], sample.iloc[50]["Date"])
        self.assertEqual(first["Delayed signal close"], sample.iloc[49]["Date"])
        self.assertEqual(first["Execution reference close"], sample.iloc[50]["Date"])
        self.assertEqual(
            first[["Idealized exposure", "Delayed exposure"]].tolist(), [1, 0]
        )
        self.assertAlmostEqual(first["Idealized less delayed pp"], 10)
        self.assertAlmostEqual(first["Idealized"], 110)
        self.assertEqual(first["Delayed"], 100)
        exit_day = rows.loc[sample.iloc[53]["Date"]]
        self.assertEqual(
            exit_day[["Idealized exposure", "Delayed exposure"]].tolist(), [0, 1]
        )
        self.assertAlmostEqual(
            exit_day["Idealized less delayed pp"], 100 * (1 - 90 / 99)
        )
        self.assertEqual(rows.index.tolist(), sample.iloc[[51, 53, 54]].Date.tolist())

    def test_residual_momentum_requires_benchmark_variation(self):
        lab = lesson(82)
        train = pd.DataFrame(
            {"SPY": -1 / 3, "QQQ": np.arange(126) / 1000},
            index=pd.RangeIndex(126, name="Date"),
        )
        score = pd.DataFrame(
            {"SPY": -1 / 3, "QQQ": np.arange(21) / 1000},
            index=pd.RangeIndex(126, 147, name="Date"),
        )
        with self.assertRaisesRegex(ValueError, "varied calibration"):
            lab.score_window(train, score)
        train["SPY"] = np.tile([-0.01, 0.01], 63)
        visible = lab.score_window(train, score)
        self.assertTrue(visible["Invalid same-window sum pp"].isna().all())
        self.assertTrue(np.isfinite(visible["Residual sum pp"]).all())
        case = lab.beta_shift_case().iloc[0]
        self.assertAlmostEqual(case["Frozen beta"], 1.2)
        self.assertAlmostEqual(
            case["Frozen intercept bp"], case["True score intercept bp"]
        )
        self.assertAlmostEqual(case["Frozen residual sum pp"], 12.6)
        self.assertAlmostEqual(case["Invalid same-window sum pp"], 0)

    def test_residual_momentum_refuses_to_fit_on_scoring_dates(self):
        run = lesson(82).score_window
        dates = pd.bdate_range("2025-01-02", periods=147).strftime("%Y-%m-%d")
        market = np.tile([-0.01, 0.01, 0.02], 49)
        tape = pd.DataFrame({"SPY": market, "QQQ": 1.3 * market}, index=dates)
        train, score = tape.iloc[:126], tape.iloc[126:]
        self.assertEqual(len(run(train, score)), 21)
        for offset in (124, 125):
            with self.assertRaisesRegex(ValueError, "before the first scoring return"):
                run(train, tape.iloc[offset : offset + 21])
        with self.assertRaisesRegex(ValueError, "chronological order"):
            run(train, score.iloc[::-1])
        with self.assertRaisesRegex(ValueError, "exactly 21"):
            run(train, score.iloc[:-1])

    def test_residual_momentum_exposes_same_window_fit_as_a_zero_sum_artifact(self):
        market = np.array([0.0625, -0.0625] * 74)[:147]
        asset = 1 / 128 + 1.5 * market
        asset[126:] += 1 / 32
        sample = panel(
            {
                name: 100 * np.r_[1, np.cumprod(1 + moves)]
                for name, moves in {"SPY": market, "QQQ": asset}.items()
            }
        )
        run = lesson(82).explore
        rows = run(sample.iloc[::-1])
        self.assertEqual(len(rows), 21)
        self.assertTrue(rows["Calibration end"].eq(sample.iloc[126]["Date"]).all())
        self.assertAlmostEqual(rows.iloc[-1]["Frozen beta"], 1.5)
        self.assertAlmostEqual(rows.iloc[-1]["Frozen intercept bp"], 10000 / 128)
        self.assertAlmostEqual(rows.iloc[-1]["Residual sum pp"], 100 * 21 / 32)
        self.assertAlmostEqual(rows.iloc[-1]["Invalid same-window sum pp"], 0)
        changed = sample.copy()
        changed.loc[147, "QQQ"] *= 1.25
        edited_rows = run(changed)
        pd.testing.assert_series_equal(rows["Frozen beta"], edited_rows["Frozen beta"])
        pd.testing.assert_series_equal(
            rows["Residual sum pp"].iloc[:-1], edited_rows["Residual sum pp"].iloc[:-1]
        )

    def test_skip_month_rank_change_uses_the_same_base_and_compounds_excluded_returns(
        self,
    ):
        sample = panel(
            {
                "A": [100] * 231 + [120] * 21 + [108],
                "B": [100] * 231 + [110] * 21 + [121],
                "Tie B": [200] * 231 + [220] * 21 + [242],
            }
        )
        run = lesson(81).explore
        rows = run(sample.iloc[::-1]).set_index("Asset")
        a = rows.loc["A"]
        self.assertEqual(
            a[["Start close", "Skip through", "As of"]].tolist(),
            sample.iloc[[0, 231, 252]].Date.tolist(),
        )
        self.assertAlmostEqual(a["Full year %"], 8)
        self.assertAlmostEqual(a["Skip month %"], 20)
        self.assertAlmostEqual(a["Latest 21 intervals %"], -10)
        self.assertEqual(
            a[["Full rank", "Skip rank", "Rank improvement from skip"]].tolist(),
            [3, 1, 2],
        )
        self.assertEqual(rows.at["B", "Full rank"], 1.5)
        self.assertEqual(rows.at["Tie B", "Skip rank"], 2.5)
        np.testing.assert_allclose(
            1 + rows["Full year %"] / 100,
            (1 + rows["Skip month %"] / 100)
            * (1 + rows["Latest 21 intervals %"] / 100),
        )
        changed = run(
            sample.assign(A=sample.A.mask(sample.index >= 232, 150))
        ).set_index("Asset")
        pd.testing.assert_series_equal(rows["Skip rank"], changed["Skip rank"])
        self.assertEqual(changed.at["A", "Full rank"], 1)

    def test_diversification_stress_changes_only_cross_asset_correlation(self):
        a = np.array([0.0625, 0.0625, -0.0625, -0.0625])
        b = np.array([0.0625, -0.0625, 0.0625, -0.0625])
        frame = panel(
            {
                name: 100 * np.r_[1, np.cumprod(1 + moves)]
                for name, moves in {"SPY": a, "TLT": b}.items()
            }
        )
        run = lesson(75).explore
        rows = run(frame.iloc[::-1]).set_index("SPY weight %")
        mid = rows.loc[50]
        self.assertAlmostEqual(mid["Diversification ratio"], np.sqrt(2))
        standalone = 100 * np.sqrt(252) * a.std(ddof=1)
        self.assertAlmostEqual(mid["Vol %"], standalone / np.sqrt(2))
        self.assertAlmostEqual(mid["Vol at +1 correlation %"], standalone)
        self.assertAlmostEqual(
            mid["Vol increase pp"], standalone * (1 - 1 / np.sqrt(2))
        )
        self.assertEqual(mid["Ratio at +1 correlation"], 1)
        np.testing.assert_allclose(rows.loc[[0, 100], "Vol increase pp"], 0, atol=1e-12)
        flat = run(frame.assign(SPY=100.0, TLT=100.0))
        self.assertTrue(flat["Ratio at +1 correlation"].isna().all())

    def test_initial_dollar_tilt_is_not_the_same_as_trade_free_drift(self):
        frame = panel({"SPY": [100, 200], "TLT": [50, 50]})
        run = lesson(71).explore
        rows = run(frame.iloc[::-1]).set_index("Asset")
        tlt = rows.loc["TLT"]
        self.assertAlmostEqual(tlt["Start %"], 50)
        self.assertAlmostEqual(tlt["End %"], 100 / 3)
        self.assertAlmostEqual(tlt["Tilted start %"], 200 / 3)
        self.assertAlmostEqual(tlt["Tilted end %"], 50)
        self.assertAlmostEqual(tlt["Tilted drift pp"], -50 / 3)
        self.assertAlmostEqual(tlt["Tilt vs equal at end pp"], 50 / 3)
        for name in ("Start %", "End %", "Tilted start %", "Tilted end %"):
            self.assertAlmostEqual(rows[name].sum(), 100)
        for name in ("Drift pp", "Tilted drift pp", "Tilt vs equal at end pp"):
            self.assertAlmostEqual(rows[name].sum(), 0)
        pd.testing.assert_frame_equal(
            run(frame.assign(TLT=frame.TLT * 20)).set_index("Asset"), rows
        )

    def test_bootstrap_withholds_large_blocks_without_removing_observed_mean(self):
        moves = np.array([0.0625, -0.0625] * 10)
        sample = panel({"SPY": 100 * np.r_[1, np.cumprod(1 + moves)]})
        run = lesson(67).explore
        rows = run(sample.iloc[::-1]).set_index("Block")
        self.assertEqual(rows["Complete blocks in sample"].tolist(), [20, 4, 1])
        np.testing.assert_allclose(rows["Observed bp"], 0, atol=1e-10)
        self.assertTrue(pd.isna(rows.at[20, "Lower bp"]))
        self.assertTrue(pd.isna(rows.at[20, "Width bp"]))
        self.assertGreater(rows.at[5, "Width bp"], 0)
        self.assertEqual(rows.at[5, "Status"], "Reported")
        short = run(sample.iloc[:-1]).set_index("Block")
        self.assertEqual(short.at[5, "Complete blocks in sample"], 3)
        self.assertTrue(pd.isna(short.at[5, "Upper bp"]))
        self.assertTrue(pd.notna(short.at[5, "Observed bp"]))

    def test_second_moment_distinguishes_down_day_size_and_frequency(self):
        moves = np.array([0.0625, 0.0625, -0.125, 0])
        sample = panel(
            {
                "Mixed": 100 * np.r_[1, np.cumprod(1 + moves)],
                "Only up": [100, 101, 102, 103, 104],
                "Flat": 100.0,
            }
        )
        rows = lesson(64).explore(sample.iloc[::-1]).set_index("Asset")
        mixed = rows.loc["Mixed"]
        self.assertAlmostEqual(mixed["Down days %"], 25)
        self.assertAlmostEqual(mixed["Up days %"], 50)
        self.assertAlmostEqual(mixed["Flat days %"], 25)
        self.assertAlmostEqual(mixed["Down share %"], 200 / 3)
        self.assertAlmostEqual(mixed["Down share vs frequency pp"], 200 / 3 - 25)
        self.assertAlmostEqual(mixed["Down day RMS %"], 12.5)
        down = mixed["Down days %"] * mixed["Down day RMS %"] ** 2
        up = mixed["Up days %"] * mixed["Up day RMS %"] ** 2
        self.assertAlmostEqual(mixed["Down share %"], 100 * down / (down + up))
        self.assertEqual(rows.at["Only up", "Down share %"], 0)
        self.assertTrue(pd.isna(rows.at["Only up", "Down day RMS %"]))
        self.assertEqual(rows.at["Flat", "Flat days %"], 100)
        self.assertTrue(pd.isna(rows.at["Flat", "Down share %"]))

    def test_robust_scale_stress_replaces_one_return_without_adding_days(self):
        moves = np.array([-0.0625, 0.0625, 0, 0, 0, 0.0625, -0.0625])
        sample = panel(
            {"Variable": 100 * np.r_[1, np.cumprod(1 + moves)], "Flat": 100.0}
        )
        rows = lesson(63).explore(sample.iloc[::-1]).set_index("Asset")
        row = rows.loc["Variable"]
        self.assertEqual(row["Observations"], len(moves))
        self.assertEqual(row["Replaced return end"], sample.iloc[-1]["Date"])
        stressed = moves.copy()
        stressed[-1] = -0.15
        scale = 100 * np.sqrt(252)
        self.assertAlmostEqual(row["Sample vol %"], scale * moves.std(ddof=1))
        self.assertAlmostEqual(row["Stress sample vol %"], scale * stressed.std(ddof=1))
        self.assertGreater(row["Sample change pp"], 0)
        self.assertAlmostEqual(row["MAD change pp"], 0)
        self.assertEqual(rows.at["Flat", "Stress MAD vol %"], 0)
        self.assertGreater(rows.at["Flat", "Stress sample vol %"], 0)

    def test_trend_delay_changes_entry_and_exit_intervals(self):
        rows = lesson(84).delay_case()
        self.assertEqual(rows["Idealized exposure"].tolist(), [1, 1, 0])
        self.assertEqual(rows["Delayed exposure"].tolist(), [0, 1, 1])
        self.assertEqual(
            list(zip(rows["Date"], rows["Execution reference close"])),
            [
                ("2026-01-09", "2026-01-08"),
                ("2026-01-12", "2026-01-09"),
                ("2026-01-13", "2026-01-12"),
            ],
        )
        np.testing.assert_allclose(rows["Idealized less delayed pp"], [10, 0, 100 / 11])
        self.assertAlmostEqual(rows.at[2, "Idealized"], 90)
        self.assertAlmostEqual(rows.at[2, "Delayed"], 9000 / 121)

    def test_growth_gap_can_differ_at_same_arithmetic_mean_and_variance(self):
        rows = lesson(52).skew_case()
        np.testing.assert_allclose(rows["Mean daily bp"], [0, 0])
        np.testing.assert_allclose(rows["Variance (decimal returns)"], [0.125, 0.125])
        np.testing.assert_allclose(rows["Second-order gap bp"], [625, 625])
        wealth = np.array([25 / 32, 27 / 32])
        np.testing.assert_allclose(rows["Ending wealth per $1"], wealth)
        np.testing.assert_allclose(rows["Gap bp"], 1e4 * (1 - np.cbrt(wealth)))
        self.assertGreater(rows.at[0, "Exact minus approximate bp"], 0)
        self.assertLess(rows.at[1, "Exact minus approximate bp"], 0)

    def test_multi_interval_selloff_can_cross_disjoint_block_boundary(self):
        rows = lesson(56).boundary_case()
        self.assertEqual(
            list(zip(rows["Start close"], rows["End close"])),
            [(i, i + 5) for i in range(6)],
        )
        col = "Five-interval return %"
        np.testing.assert_allclose(
            rows.loc[rows["Disjoint from close 0"], col], [-19, -10]
        )
        worst = rows.loc[np.isclose(rows[col], rows[col].min())]
        self.assertEqual(worst["Start close"].tolist(), [1, 2, 3])
        np.testing.assert_allclose(worst[col], 100 * (0.9**3 - 1))

    def test_pre_window_peak_can_keep_a_drawdown_open(self):
        rows = lesson(57).history_case().set_index("View")
        self.assertEqual(rows["As of"].tolist(), ["2026-01-12"] * 2)
        self.assertEqual(rows["Current spell"].tolist(), [0, 5])
        self.assertEqual(rows["Longest recovered spell"].tolist(), [1, 0])
        self.assertEqual(
            rows.at["Window only", "Longest recovered spell end"], "2026-01-12"
        )
        full = rows.loc["Including prior marks"]
        self.assertTrue(pd.isna(full["Longest recovered spell end"]))
        self.assertEqual(full["Current peak date"], "2026-01-05")
        self.assertEqual(full["Current trough date"], "2026-01-09")
        self.assertAlmostEqual(full["Current trough %"], -8)

    def test_identical_absolute_return_paths_can_have_opposite_signed_correlation(self):
        rows = lesson(59).sign_case().set_index("Path")
        self.assertEqual(rows["Lag"].tolist(), [1, 1])
        self.assertEqual(rows["Pairs"].tolist(), [15, 15])
        # In 1% units, the centered cross-product is 20.4 and both centered sums of squares are 33.6.
        np.testing.assert_allclose(rows["Absolute return correlation"], 306 / 504)
        self.assertGreater(rows.at["Signs in blocks", "Correlation"], 0.83)
        self.assertLess(rows.at["Signs alternate", "Correlation"], -0.89)

    def test_same_mad_does_not_imply_same_worst_session(self):
        rows = lesson(63).tail_case().set_index("Asset")
        self.assertEqual(rows["Observations"].tolist(), [7, 7])
        self.assertEqual(rows["Worst session return %"].tolist(), [-2.0, -15.0])
        scale = np.sqrt(252)
        np.testing.assert_allclose(rows["MAD vol %"], 1.4826 * scale)
        self.assertAlmostEqual(rows.at["Base", "Sample vol %"], scale * np.sqrt(2))
        self.assertAlmostEqual(
            rows.at["Deeper loss", "Sample vol %"], scale * np.sqrt(1462 / 42)
        )

    def test_hac_same_return_distribution_can_widen_or_narrow_uncertainty(self):
        rows = lesson(66).ordering_case()
        np.testing.assert_allclose(rows["Mean bp"], [0, 0], atol=1e-12)
        np.testing.assert_allclose(rows["IID SE bp"], [100 / np.sqrt(12)] * 2)
        # The 11 adjacent products sum to 9 or -11 in units of a squared 1% move.
        np.testing.assert_allclose(rows["HAC 1-lag SE bp"], 100 * np.sqrt([21, 1]) / 12)

    def test_hac_bandwidth_changes_uncertainty_without_changing_the_mean(self):
        moves = np.array([0.0625, -0.0625] * 6)
        sample = panel({"A": 100 * np.r_[1, np.cumprod(1 + moves)]})
        run = lesson(66).explore
        row = run(sample.iloc[::-1]).iloc[0]
        n = len(moves)
        distance = np.abs(np.arange(n)[:, None] - np.arange(n))
        x = moves - moves.mean()
        for col, lag in (("IID SE bp", 0), ("HAC SE bp", 5), ("HAC 10-lag SE bp", 10)):
            weights = np.maximum(1 - distance / (lag + 1), 0)
            self.assertAlmostEqual(row[col], 10000 * np.sqrt(x @ weights @ x) / n)
        self.assertLess(row["HAC SE bp"], row["IID SE bp"])
        self.assertAlmostEqual(row["Mean bp"], 0)
        self.assertEqual([row["Lag 5 pairs"], row["Lag 10 pairs"]], [7, 2])
        short = run(sample.iloc[:10]).iloc[0]
        self.assertTrue(pd.notna(short["HAC SE bp"]))
        self.assertTrue(pd.isna(short["HAC 10-lag SE bp"]))

    def test_bipower_gap_can_turn_negative_when_the_same_large_moves_cluster(self):
        from examples.practice_data import practice_frame

        sample = practice_frame(65)
        rows = lesson(65).explore(sample.iloc[::-1]).set_index("Asset")
        separate, clustered = rows.loc["Separate moves"], rows.loc["Adjacent moves"]
        self.assertAlmostEqual(separate["Quadratic"], 3 * np.log(2) ** 2)
        self.assertAlmostEqual(clustered["Quadratic"], separate["Quadratic"])
        self.assertEqual(separate["Bipower"], 0)
        self.assertEqual(separate["Positive gap share %"], 100)
        self.assertAlmostEqual(
            clustered["Bipower"] / clustered["Quadratic"], 7 * np.pi / 18
        )
        self.assertAlmostEqual(
            clustered["Signed gap share %"], 100 * (1 - 7 * np.pi / 18)
        )
        self.assertEqual(clustered["Positive gap share %"], 0)
        self.assertEqual(clustered["Adjacent pairs"], 6)
        self.assertTrue(pd.isna(rows.loc["Flat", "Signed gap share %"]))

    def test_bipower_calendar_rejects_false_adjacency_across_missing_flat_close(self):
        run = lesson(65).explore
        sample = panel({"A": [100, 110, 110, 121]})
        dates = sample["Date"].tolist()
        complete = run(sample.iloc[::-1], expected_sessions=dates).iloc[0]
        missing = sample.drop(index=2)
        observed = run(missing).iloc[0]
        self.assertAlmostEqual(complete["Quadratic"], observed["Quadratic"])
        self.assertEqual(complete["Bipower"], 0)
        self.assertEqual(complete["Signed gap share %"], 100)
        self.assertAlmostEqual(observed["Signed gap share %"], 100 * (1 - np.pi / 2))
        self.assertEqual(
            (complete["Adjacent pairs"], observed["Adjacent pairs"]), (2, 1)
        )
        with self.assertRaisesRegex(ValueError, "1 missing: 2024-01-03"):
            run(missing, expected_sessions=dates)

    def test_square_root_impact_changes_net_edge_without_changing_fill_assumptions(
        self,
    ):
        rows = lesson(135).size_impact_case().set_index("Case")
        np.testing.assert_allclose(rows["Order USD"], [10000, 22500, 40000])
        np.testing.assert_allclose(rows["Impact bp"], [10, 15, 20])
        np.testing.assert_allclose(rows["Impact USD"], [10, 33.75, 80])
        np.testing.assert_allclose(rows["Linear fee USD"], [5, 11.25, 20])
        np.testing.assert_allclose(rows["Net USD"], [5, 0, -20], atol=1e-10)

    def test_downside_beta_pooled_slope_can_reverse_both_conditional_slopes(self):
        tape, result = load(next(EXAMPLES.glob("69_*.py"))).pooling_case()
        self.assertEqual(len(tape), 6)
        rows = result.set_index("Subset")
        self.assertEqual(rows["Pairs"].tolist(), [3, 3, 0, 6])
        np.testing.assert_allclose(rows.loc[["Down", "Up", "All"], "Beta"], [1, 1, -2])
        np.testing.assert_allclose(rows.loc[["Down", "Up"], "QQQ mean %"], [5, -5])
        np.testing.assert_allclose(
            rows.loc[["Down", "Up"], "Mean return ratio"], [-2.5, -2.5]
        )

    def test_downside_deviation_uses_one_complete_session_sample(self):
        run = lesson(54).downside_stats
        frame = pd.DataFrame({"A": [-0.02, 0.03, 0.0], "B": [-0.02, 0.03, 0.0]})
        for bad in (np.nan, pd.NA, np.inf):
            invalid = frame.astype("Float64")
            invalid.at[2, "A"] = bad
            with (
                self.subTest(bad=bad),
                self.assertRaisesRegex(ValueError, "complete finite return panel"),
            ):
                run(invalid, 0)
        _, down, ratio = run(frame, 0)
        np.testing.assert_allclose(down, [0.02 * np.sqrt(252 / 3)] * 2)
        self.assertEqual(ratio.iloc[0], ratio.iloc[1])
        for hurdle in (-1, -1.01, np.nan, np.inf):
            with (
                self.subTest(hurdle=hurdle),
                self.assertRaisesRegex(ValueError, "annual hurdle"),
            ):
                run(frame, hurdle)
        self.assertLess(run(frame, -0.05)[0], 0)

    def test_downside_deviation_retains_shortfall_frequency_in_denominator(self):
        rows = load(next(EXAMPLES.glob("54_*.py"))).frequency_case()
        np.testing.assert_allclose(rows["Mean session return %"], [1, 1])
        self.assertEqual(rows["Shortfall sessions"].tolist(), [1, 4])
        np.testing.assert_allclose(rows["Shortfall-only RMS %"], [4, 3])
        np.testing.assert_allclose(rows["All-session downside %"], np.sqrt([2, 4.5]))
        np.testing.assert_allclose(rows["Worst session %"], [-4, -3])
        np.testing.assert_allclose(
            rows["Annualized Sortino (zero target)"], np.sqrt(252 / np.array([2, 4.5]))
        )

    def test_ewma_warmup_does_not_eliminate_seed_dependence(self):
        rows = load(next(EXAMPLES.glob("61_*.py"))).seed_case()
        self.assertEqual(rows["Observed returns"].tolist(), [20, 40, 20, 40])
        self.assertEqual(rows["Forecast for return #"].tolist(), [21, 41, 21, 41])
        np.testing.assert_allclose(
            rows["First-square seed vol %"],
            [5.61727179, 3.14067371, 8.27296983, 6.78416072],
        )
        np.testing.assert_allclose(
            rows["20-return mean-square seed vol %"],
            [2.43926218, 1.56077734, 2.43926218, 2.07476733],
        )

    def test_ewma_decay_comparison_uses_only_returns_before_the_forecast_date(self):
        moves = np.array([0.0] * 20 + [0.25, 0.0, 0.0])
        frame = panel({"SPY": 100 * np.r_[1, np.cumprod(1 + moves)]})
        rows = lesson(61).explore(frame.iloc[::-1]).set_index("Date")
        self.assertEqual(len(rows), 3)
        shock = rows.iloc[0]
        self.assertEqual(shock["Last input date"], frame.iloc[20]["Date"])
        self.assertEqual(shock["Absolute move %"], 25)
        self.assertEqual(shock["Forecast daily %"], 0)
        self.assertEqual(shock["Slow forecast daily %"], 0)
        for name, decay in (
            ("Forecast daily %", 0.94),
            ("Slow forecast daily %", 0.98),
        ):
            expected = 25 * np.sqrt(1 - decay)
            self.assertAlmostEqual(rows.iloc[1][name], expected)
            self.assertAlmostEqual(rows.iloc[2][name], expected * np.sqrt(decay))
        self.assertEqual(rows.iloc[1]["Last input date"], frame.iloc[21]["Date"])

    def test_monthly_sharpe_shortcut_misranks_persistent_process_by_exact_path_moments(
        self,
    ):
        from fractions import Fraction
        from itertools import product

        rows = lesson(60).sharpe_case().set_index("Case")
        for name, stay_numerator in [("Independent", 2), ("Persistent", 3)]:
            denominator = 2 * 4**11
            total_weight = first_moment = second_moment = 0
            for path in product((-1, 1), repeat=12):
                stays = sum(a == b for a, b in zip(path, path[1:]))
                weight = stay_numerator**stays * (4 - stay_numerator) ** (11 - stays)
                outcome = sum(path)
                total_weight += weight
                first_moment += weight * outcome
                second_moment += weight * outcome**2
            self.assertEqual(total_weight, denominator)
            self.assertEqual(first_moment, 0)
            variance = Fraction(second_moment, denominator)
            self.assertEqual(rows.at[name, "Variance multiplier"], float(variance))
            self.assertAlmostEqual(
                rows.at[name, "12-month sum ratio"], 6 / np.sqrt(float(variance))
            )
        self.assertEqual(rows["Monthly Sharpe"].tolist(), [0.5, 0.5, 0.4])
        persistent, control = "Persistent", "Lower monthly ratio, independent"
        self.assertGreater(
            rows.at[persistent, "Square-root-of-12 shortcut"],
            rows.at[control, "Square-root-of-12 shortcut"],
        )
        self.assertLess(
            rows.at[persistent, "12-month sum ratio"],
            rows.at[control, "12-month sum ratio"],
        )

    def test_variance_ratio_uses_distinct_complete_dates_for_each_anchor(self):
        powers = np.array([1, 1, 0, 0, 0, -1, -1, 0, 0, 0, 1, 6], dtype=float)
        prices = 100 * (2.0 ** np.r_[0, powers.cumsum()])
        sample = panel({"Series": prices, "Flat": 100.0})
        run = lesson(60).explore
        rows = run(sample.iloc[::-1]).set_index("Asset")
        self.assertEqual(
            rows.loc["Series", ["Complete blocks", "Shifted complete blocks"]].tolist(),
            [2, 2],
        )
        self.assertAlmostEqual(rows.at["Series", "Variance ratio"], 3.6)
        self.assertAlmostEqual(rows.at["Series", "Shifted variance ratio"], 0)
        self.assertTrue(pd.isna(rows.at["Flat", "Variance ratio"]))
        self.assertTrue(pd.isna(rows.at["Flat", "Shifted variance ratio"]))
        pd.testing.assert_frame_equal(rows, run(sample.iloc[:-1]).set_index("Asset"))
        short = run(sample.iloc[:11]).set_index("Asset")
        self.assertEqual(short.at["Series", "Shifted complete blocks"], 1)
        self.assertTrue(pd.isna(short.at["Series", "Shifted variance ratio"]))

    def test_variance_ratio_is_undefined_for_identical_nonzero_returns(self):
        prices = 2.0 ** np.arange(32)
        sample = panel({"Constant growth": prices})
        rows = lesson(60).explore(sample)
        self.assertEqual(
            rows.loc[0, ["Complete blocks", "Shifted complete blocks"]].tolist(), [6, 6]
        )
        self.assertTrue(
            rows[["Variance ratio", "Shifted variance ratio"]].isna().all().all()
        )

    def test_serial_dependence_separates_direction_and_magnitude_on_matching_pairs(
        self,
    ):
        moves = np.array([0.0625, -0.0625] * 3 + [0.25, -0.25] * 3)
        frame = panel({"SPY": 100 * np.r_[1, np.cumprod(1 + moves)]})
        run = lesson(59).explore
        rows = run(frame.iloc[::-1]).set_index("Lag")
        self.assertEqual(rows["Pairs"].tolist(), [11, 10, 7, 2])
        self.assertAlmostEqual(
            rows.at[1, "Correlation"], np.corrcoef(moves[1:], moves[:-1])[0, 1]
        )
        self.assertLess(rows.at[1, "Correlation"], 0)
        self.assertAlmostEqual(rows.at[1, "Absolute return correlation"], 5 / 6)
        self.assertTrue(pd.isna(rows.at[10, "Correlation"]))
        self.assertTrue(pd.isna(rows.at[10, "Absolute return correlation"]))
        flat = run(frame.assign(SPY=100.0))
        self.assertTrue(
            flat[["Correlation", "Absolute return correlation"]].isna().all().all()
        )

    def test_disjoint_five_interval_blocks_can_split_a_rolling_loss(self):
        sample = panel({"Asset": [100, 100, 100, 100, 100, 80, 64, 64, 64, 64, 64]})
        run = lesson(56).explore
        row = run(sample.iloc[::-1]).iloc[0]
        self.assertAlmostEqual(row["Worst day %"], -20)
        self.assertAlmostEqual(row["Worst five %"], -36)
        self.assertEqual(row["Five-day start"], "2024-01-02")
        self.assertEqual(row["Five-day end"], "2024-01-07")
        self.assertAlmostEqual(row["Worst disjoint five %"], -20)
        self.assertEqual(row["Disjoint worst end"], "2024-01-06")
        self.assertEqual([row["Rolling windows"], row["Disjoint blocks"]], [6, 2])
        appended = panel({"Asset": sample["Asset"].tolist() + [32]})
        trailing = run(appended).iloc[0]
        self.assertAlmostEqual(trailing["Worst five %"], -50)
        self.assertEqual(trailing["Disjoint blocks"], 2)
        self.assertAlmostEqual(trailing["Worst disjoint five %"], -20)
        with self.assertRaisesRegex(ValueError, "six observed closes"):
            run(sample.iloc[:5])

    def test_turnover_base_and_order_size_change_after_overnight_drift(self):
        case = lesson(95).overnight_case().set_index("Rebalance")
        close, opened = case.loc["Previous close"], case.loc["Next open"]
        self.assertEqual(
            (close["Sold USD"], close["Bought USD"], close["Gross traded %"]),
            (10, 10, 20),
        )
        self.assertEqual(
            (opened["Pre-trade NAV USD"], opened["Target each USD"]), (106, 53)
        )
        self.assertEqual(
            (opened["Sold USD"], opened["Bought USD"], opened["Gross traded USD"]),
            (13, 13, 26),
        )
        self.assertAlmostEqual(opened["Gross traded %"], 100 * 26 / 106)
        np.testing.assert_allclose(
            case["A before USD"] - case["Sold USD"], case["Target each USD"]
        )
        np.testing.assert_allclose(
            case["B before USD"] + case["Bought USD"], case["Target each USD"]
        )

    def test_turnover_cap_applies_to_orders_but_only_fills_change_holdings(self):
        run = lesson(95).execution_case
        choices = run().set_index("Stage")
        self.assertEqual(choices.loc["Desired", "Half-gross risky %"], 20)
        self.assertEqual(choices.loc["Submitted", "Half-gross risky %"], 15)
        filled = choices.loc["Filled"]
        self.assertEqual(
            filled[["A weight %", "B weight %", "Cash %"]].tolist(), [45, 46, 9]
        )
        self.assertEqual(
            filled[
                [
                    "Gross traded %",
                    "Half-gross risky %",
                    "Matched %",
                    "Cash-inclusive change %",
                ]
            ].tolist(),
            [21, 10.5, 6, 15],
        )
        self.assertEqual(choices.at["Submitted", "Bought %"] - filled["Bought %"], 9)
        for cap_sell, cap_buy in [(15, 15), (4, 15)]:
            replay = run(cap_sell, cap_buy).set_index("Stage")
            pd.testing.assert_frame_equal(replay.iloc[:2], choices.iloc[:2])
            self.assertEqual(replay.at["Filled", "Bought %"], cap_sell)
            self.assertEqual(replay.at["Filled", "Cash %"], 0)

    def test_sortino_positive_hurdle_changes_both_terms_without_dropping_sessions(self):
        rows = (
            lesson(54)
            .explore(
                panel(
                    {
                        "Flat": [100, 100, 100],
                        "Mixed": [100, 90, 90],
                        "Above": [100, 102, 104],
                    }
                )
            )
            .set_index("Asset")
        )
        daily = 1.05 ** (1 / 252) - 1
        self.assertAlmostEqual(rows.at["Flat", "5% hurdle daily bp"], 1e4 * daily)
        self.assertEqual(rows.at["Flat", "Downside %"], 0)
        self.assertTrue(pd.isna(rows.at["Flat", "Sortino (zero target)"]))
        self.assertAlmostEqual(
            rows.at["Flat", "Downside at 5% hurdle %"], 100 * np.sqrt(252) * daily
        )
        self.assertAlmostEqual(rows.at["Flat", "Sortino (5% hurdle)"], -np.sqrt(252))
        shortfall = np.sqrt(252 * (((-0.10 - daily) ** 2 + daily**2) / 2))
        self.assertAlmostEqual(
            rows.at["Mixed", "Downside at 5% hurdle %"], 100 * shortfall
        )
        self.assertAlmostEqual(
            rows.at["Mixed", "Sortino (5% hurdle)"], 252 * (-0.05 - daily) / shortfall
        )
        self.assertEqual(rows.at["Above", "Downside at 5% hurdle %"], 0)
        self.assertTrue(pd.isna(rows.at["Above", "Sortino (5% hurdle)"]))

    def test_payoff_break_even_compares_hit_rates_on_the_same_nonflat_basis(self):
        moves = [0.0625, 0.0, 0.0625, 0.0625, -0.25]
        frame = panel(
            {
                "Mixed": 100 * np.r_[1, np.cumprod(1 + np.array(moves))],
                "Only wins": [100, 101, 102, 103, 104, 105],
                "Flat": [100] * 6,
            }
        )
        rows = lesson(53).explore(frame).set_index("Asset")
        row = rows.loc["Mixed"]
        self.assertAlmostEqual(row["Win days %"], 60)
        self.assertAlmostEqual(row["Flat days %"], 20)
        self.assertAlmostEqual(row["Nonflat win %"], 75)
        self.assertAlmostEqual(row["Break-even nonflat win %"], 80)
        self.assertAlmostEqual(row["Hit vs break-even pp"], -5)
        self.assertAlmostEqual(row["Mean bp"], -125)
        self.assertAlmostEqual(
            row["Mean bp"], row["Win contribution bp"] + row["Loss contribution bp"]
        )
        self.assertTrue(
            rows.loc[["Only wins", "Flat"], "Break-even nonflat win %"].isna().all()
        )
        self.assertTrue(pd.isna(rows.at["Flat", "Nonflat win %"]))

    def test_risk_budget_tilt_changes_fitted_shares_and_not_proportionally_capital(
        self,
    ):
        low = [0.0625, 0.0625, -0.0625, -0.0625]
        high = [0.125, -0.125, 0.125, -0.125]
        frame = panel(
            {
                name: 100 * np.r_[1, np.cumprod(1 + np.array(moves))]
                for name, moves in {"Low": low, "High": high}.items()
            }
        )
        result = lesson(79).explore(frame)
        np.testing.assert_allclose(result["Risk share %"], [50, 50])
        np.testing.assert_allclose(result["Tilted budget %"], [200 / 3, 100 / 3])
        np.testing.assert_allclose(
            result["Tilted risk share %"], result["Tilted budget %"]
        )
        self.assertAlmostEqual(result.at[0, "Capital %"], 200 / 3)
        expected = 100 * (2 * np.sqrt(2)) / (1 + 2 * np.sqrt(2))
        self.assertAlmostEqual(result.at[0, "Tilted capital %"], expected)
        self.assertAlmostEqual(result["Capital change pp"].sum(), 0)
        with self.assertRaisesRegex(ValueError, "positive normalized budgets"):
            lesson(79).solve(np.eye(2), np.array([0.0, 1.0]))

    def test_second_order_growth_gap_tracks_small_moves_but_misses_large_moves(self):
        run = lesson(52).explore
        rows = run(
            panel(
                {
                    "Steady": [100, 100, 100],
                    "Small": [100, 101, 99.99],
                    "Large": [100, 150, 75],
                    "Positive mean": [100, 130, 117],
                }
            )
        )
        rows = rows.set_index("Asset")
        self.assertAlmostEqual(rows.at["Steady", "Gap bp"], 0)
        self.assertAlmostEqual(rows.at["Steady", "Second-order gap bp"], 0)
        self.assertAlmostEqual(rows.at["Small", "Second-order gap bp"], 0.5)
        self.assertLess(abs(rows.at["Small", "Exact minus approximate bp"]), 0.00002)
        exact_large = 10000 * (1 - np.sqrt(0.75))
        self.assertAlmostEqual(rows.at["Large", "Gap bp"], exact_large)
        self.assertAlmostEqual(rows.at["Large", "Second-order gap bp"], 1250)
        self.assertAlmostEqual(
            rows.at["Large", "Exact minus approximate bp"], exact_large - 1250
        )
        self.assertAlmostEqual(
            rows.at["Positive mean", "Second-order gap bp"], 200 / 1.1
        )

    def test_covariance_shrinkage_condition_and_later_risk_can_disagree(self):
        lab = lesson(76)
        training, later_a, later_b = lab.synthetic_returns()
        np.testing.assert_allclose(
            np.cov(training, rowvar=False), [[1, 0.95], [0.95, 1.21]]
        )
        result = lab.frozen_weight_check(training, later_a, later_b)
        self.assertEqual(result["Shrinkage %"].tolist(), [0, 50])
        np.testing.assert_allclose(
            result["Synthetic A weight %"], [100 * 26 / 31, 100 * 7 / 12]
        )
        np.testing.assert_allclose(
            result["Synthetic train condition"], [13.811, 2.573], atol=0.001
        )
        np.testing.assert_allclose(
            result["Later path 1 daily vol %"], [0.899, 1.017], atol=0.001
        )
        np.testing.assert_allclose(
            result["Later path 2 daily vol %"], [1.685, 1.239], atol=0.001
        )
        changed = lab.frozen_weight_check(training, 3 * later_a, later_b)
        pd.testing.assert_frame_equal(
            result.drop(columns="Later path 1 daily vol %"),
            changed.drop(columns="Later path 1 daily vol %"),
        )
        np.testing.assert_allclose(
            changed["Later path 1 daily vol %"], 3 * result["Later path 1 daily vol %"]
        )

    def test_shrinkage_cannot_restore_a_constant_assets_variance(self):
        lab = lesson(76)
        case = lab.rank_case()
        self.assertEqual(case["Numerical rank"].tolist(), [1, 2, 2, 1, 1, 1])
        np.testing.assert_allclose(
            case["Condition number"], [np.nan, 3, 1, np.nan, np.nan, np.nan]
        )
        np.testing.assert_allclose(case["Smallest eigenvalue"], [0, 0.5, 1, 0, 0, 0])
        for unit in (1e-22, 1, 1e22):
            near_singular = unit * np.diag([1.0, 1e-17])
            condition, _, rank = lab.condition_audit(near_singular)
            self.assertTrue(np.isnan(condition))
            self.assertEqual(rank, 1)
            condition, _, rank = lab.condition_audit(unit * np.diag([1.0, 0.5]))
            self.assertAlmostEqual(condition, 2)
            self.assertEqual(rank, 2)
        frame = pd.DataFrame(
            {
                "Date": ["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07"],
                "Varying": [8, 10, 9, 13],
                "Constant returns": [27, 18, 12, 8],
            }
        )
        self.assertTrue(lab.explore(frame)["Condition number"].isna().all())

    def test_pca_uses_the_same_observations_to_show_scale_effects(self):
        # Exact binary fractions give orthogonal returns and a 4:1 variance ratio.
        low = [0.0625, 0.0625, -0.0625, -0.0625]
        high = [0.125, -0.125, 0.125, -0.125]
        frame = panel(
            {
                name: 100 * np.r_[1, np.cumprod(1 + np.array(moves))]
                for name, moves in {"Low": low, "High": high}.items()
            }
        )
        run = lesson(77).explore
        rows = run(frame.iloc[::-1]).set_index("Component")
        np.testing.assert_allclose(rows["Explained %"], [50, 50])
        np.testing.assert_allclose(rows["Covariance explained %"], [80, 20])
        self.assertAlmostEqual(rows.at["PC2", "Cumulative %"], 100)
        self.assertAlmostEqual(rows.at["PC2", "Covariance cumulative %"], 100)
        self.assertTrue(pd.isna(rows.at["PC1", "Correlation PC1 leads"]))
        self.assertEqual(rows.at["PC1", "Covariance PC1 leads"], "High")

    def test_pca_reports_both_equal_leads_for_unique_shared_direction(self):
        prices = [100, 105, 93, 104]
        frame = panel({"A": prices, "B": prices})
        rows = lesson(77).explore(frame)
        for prefix in ("Correlation", "Covariance"):
            self.assertEqual(rows.at[0, f"{prefix} PC1 leads"], "A, B")
        self.assertAlmostEqual(rows.at[0, "Explained %"], 100)
        self.assertAlmostEqual(rows.at[0, "Covariance explained %"], 100)
        with self.assertRaisesRegex(ValueError, "nonconstant"):
            lesson(77).explore(frame.assign(B=100.0))

    def test_stress_attribution_uses_previous_close_weights_before_selecting_the_worst_day(
        self,
    ):
        from examples.practice_data import practice_frame

        frame = practice_frame(93)
        run = lesson(80).explore
        result = run(frame.iloc[::-1]).set_index("Asset")
        spy = result.loc["SPY"]
        self.assertEqual(spy["Stress date"], "2024-06-04")
        self.assertEqual(spy["Weights as of"], "2024-06-03")
        self.assertEqual(spy["Equal-weight worst date"], "2024-06-05")
        self.assertAlmostEqual(spy["Cash weight %"], 20)
        self.assertAlmostEqual(spy["Contribution pp"], -6)
        self.assertAlmostEqual(
            result["Contribution pp"].sum(), spy["Portfolio return %"]
        )
        frame.loc[1, "Weight SPY"] = 0
        self.assertAlmostEqual(
            run(frame).set_index("Asset").at["SPY", "Contribution pp"], -6
        )

    def test_stress_attribution_rejects_missing_and_overallocated_start_weights(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(93)
        run = lesson(80).explore
        with self.assertRaisesRegex(ValueError, "weight column for every asset"):
            run(frame.drop(columns="Weight SPY"))
        for weight in (None, 1.1, -0.1):
            changed = frame.copy()
            changed.loc[0, "Weight SPY"] = weight
            with (
                self.subTest(weight=weight),
                self.assertRaisesRegex(ValueError, "start weights"),
            ):
                run(changed)

    def test_frozen_hedge_can_amplify_variance_after_a_beta_reversal(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(70)
        run = lesson(70).explore
        rows = run(frame).set_index("Period")
        self.assertAlmostEqual(rows.at["Calibration", "Residual beta"], 0)
        held = rows.loc["Holdout"]
        self.assertAlmostEqual(held["Beta used"], 1)
        self.assertAlmostEqual(held["Observed beta"], -1)
        self.assertAlmostEqual(held["Residual beta"], -2)
        self.assertAlmostEqual(held["Residual vol %"], 2 * held["Raw vol %"])
        self.assertAlmostEqual(held["Variance removed %"], -300)
        frame.loc[frame.index[-1], "QQQ"] *= 0.9
        changed = run(frame).set_index("Period")
        pd.testing.assert_series_equal(
            changed.loc["Calibration"], rows.loc["Calibration"]
        )
        self.assertEqual(changed.at["Holdout", "Beta used"], held["Beta used"])

    def test_hedge_diagnostic_keeps_undefined_beta_and_ratios_blank(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(70)
        frame.loc[5:, "SPY"] = frame.loc[4, "SPY"]
        frame.loc[5:, "QQQ"] = frame.loc[4, "QQQ"]
        held = lesson(70).explore(frame).set_index("Period").loc["Holdout"]
        self.assertEqual(held["Residual vol %"], 0)
        for field in ("Observed beta", "Residual beta", "Variance removed %"):
            self.assertTrue(pd.isna(held[field]))

    def test_constant_nonzero_returns_do_not_identify_beta_or_variance_reduction(self):
        run = lesson(70).explore
        # Prices change on every date; the first three returns are all -1/3.
        constant_training = [27, 18, 12, 8, 9, 8, 10]
        with self.assertRaisesRegex(ValueError, "benchmark must vary in training"):
            run(panel({"SPY": constant_training, "QQQ": constant_training}))

        constant_holdout = [100, 90, 110, 27, 18, 12, 8]
        held = run(panel({"SPY": constant_holdout, "QQQ": constant_holdout})).iloc[-1]
        self.assertEqual((held["Raw vol %"], held["Residual vol %"]), (0.0, 0.0))
        for field in ("Observed beta", "Residual beta", "Variance removed %"):
            self.assertTrue(pd.isna(held[field]), field)

        varied_holdout = [100, 90, 110, 27, 28, 26, 30]
        mixed = run(panel({"SPY": varied_holdout, "QQQ": constant_holdout})).iloc[-1]
        self.assertAlmostEqual(mixed["Observed beta"], 0)
        self.assertGreater(mixed["Residual vol %"], 0)
        self.assertTrue(pd.isna(mixed["Variance removed %"]))

    def test_underwater_duration_does_not_count_status_flags_as_prices(self):
        mod = load(next(EXAMPLES.glob("57_*.py")))
        bars = pd.DataFrame(
            {
                "Date": ["2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09"],
                "SPY": [100, 95, True, 98],
            }
        )
        for flag in (True, np.bool_(True), pd.NA, "bad"):
            bars.at[2, "SPY"] = flag
            with (
                self.subTest(flag=flag),
                self.assertRaisesRegex(ValueError, "complete finite positive"),
            ):
                mod.explore(bars)
        bars.at[2, "SPY"] = "96"
        self.assertEqual(mod.explore(bars).at[0, "Current spell"], 3)
        self.assertAlmostEqual(mod.explore(bars).at[0, "Current trough %"], -5)
        bars.at[2, "SPY"] = 1
        self.assertAlmostEqual(mod.explore(bars).at[0, "Current trough %"], -99)

    def test_underwater_duration_separates_open_age_and_completed_recovery(self):
        from examples.practice_data import practice_frame

        rows = lesson(57).explore(practice_frame(57).iloc[::-1]).set_index("Asset")
        spy = rows.loc["SPY"]
        self.assertEqual(
            (
                spy["Longest spell"],
                spy["Current spell"],
                spy["Longest recovered spell"],
            ),
            (2, 2, 1),
        )
        self.assertEqual(spy["Longest recovered spell end"], "2024-06-05")
        self.assertEqual(spy["Current status"], "Open at sample end")
        self.assertEqual(spy["Current peak date"], "2024-06-06")
        self.assertEqual(spy["Current trough date"], "2024-06-07")
        self.assertAlmostEqual(spy["Current trough %"], -10)
        self.assertEqual(rows.at["TLT", "Longest recovered spell"], 0)
        self.assertTrue(pd.isna(rows.at["TLT", "Longest recovered spell end"]))
        self.assertEqual(rows.at["QQQ", "Longest recovered spell"], 2)
        self.assertTrue(pd.isna(rows.at["QQQ", "Current trough date"]))

    def test_underwater_duration_chooses_earliest_completed_recovery_on_tie(self):
        frame = panel({"SPY": [100, 90, 100, 80, 105, 100]})
        row = lesson(57).explore(frame).iloc[0]
        self.assertEqual(row["Longest recovered spell"], 1)
        self.assertEqual(row["Longest recovered spell end"], "2024-01-03")
        self.assertEqual(row["Current peak date"], "2024-01-05")

    def test_tail_loss_exact_mass_differs_from_the_inclusive_threshold_mean(self):
        from examples.practice_data import practice_frame

        run = lesson(55).explore
        frame = practice_frame(55)
        rows = run(frame.iloc[::-1]).set_index("Asset")
        self.assertEqual(rows.at["SPY", "Tail days"], 3)
        self.assertEqual(rows.at["SPY", "Exact tail mass (days)"], 1.5)
        self.assertAlmostEqual(rows.at["SPY", "Tail mean %"], (12.5 + 6.25 + 6.25) / 3)
        self.assertAlmostEqual(
            rows.at["SPY", "Exact ES 5% tail %"], (12.5 + 0.5 * 6.25) / 1.5
        )
        self.assertEqual(rows.at["TLT", "Tail days"], 30)
        self.assertEqual(rows.at["TLT", "Exact ES 5% tail %"], 0)

    def test_path_efficiency_requires_all_63_intervals(self):
        f = panel({"SPY": 100 + np.arange(64), "Flat": [20.0] * 64})
        with self.assertRaises(ValueError):
            lesson(86).explore(f.iloc[1:])
        ratios = lesson(86).explore(f).set_index("Asset")["Efficiency"]
        self.assertAlmostEqual(ratios.SPY, 1.0)
        self.assertTrue(pd.isna(ratios.Flat))

    def test_frozen_selection_keeps_holdout_rows_out_when_history_grows(self):
        calculator = lesson(99)
        dates = pd.bdate_range("2023-01-02", periods=420)
        price = (
            100 + np.linspace(0, 20, len(dates)) + 5 * np.sin(np.arange(len(dates)) / 7)
        )
        frame = pd.DataFrame({"Date": dates.strftime("%Y-%m-%d"), "SPY": price})
        initial = calculator.explore(frame.iloc[:410]).set_index("Period")
        appended = frame.copy()
        first_test = appended.Date.gt(calculator.SELECTION_END).idxmax()
        appended.loc[first_test, "SPY"] *= 1.5
        revised = calculator.explore(appended).set_index("Period")
        pd.testing.assert_series_equal(
            initial.loc["Selection"], revised.loc["Selection"]
        )
        self.assertLessEqual(revised.at["Selection", "End"], calculator.SELECTION_END)
        self.assertGreater(
            revised.at["Untouched test", "Start"], calculator.SELECTION_END
        )
        self.assertEqual(
            revised.at["Untouched test", "Observations"],
            initial.at["Untouched test", "Observations"] + 10,
        )
        with self.assertRaisesRegex(ValueError, "fixed cutoff"):
            calculator.explore(frame.loc[frame.Date.le(calculator.SELECTION_END)])
        flat = calculator.explore(frame.assign(SPY=100.0)).set_index("Period")
        self.assertEqual(flat.at["Selection", "Lookback"], 20)

    def test_frozen_selection_breaks_exact_round_trip_ties_by_shortest_lookback(self):
        calculator = lesson(99)
        holidays = pd.to_datetime(
            ["2024-02-19", "2024-03-29", "2024-05-27", "2024-06-19"]
        )
        dates = pd.bdate_range("2024-01-30", "2024-07-01").difference(holidays)
        closes = (
            [130.0] * 50
            + [60.0] * 32
            + [110.0] * 18
            + [85.0, 85.0, 85.0, 88.0, 85.0, 75.0]
        )
        frame = pd.DataFrame({"Date": dates.strftime("%Y-%m-%d"), "SPY": closes})
        tied = calculator.explore(frame).set_index("Period")
        self.assertEqual(tied.at["Selection", "Lookback"], 20)
        self.assertEqual(tied.at["Selection", "Rule return %"], 0.0)
        self.assertEqual(tied.at["Untouched test", "Start"], "2024-07-01")
        self.assertEqual(tied.at["Untouched test", "Rule return %"], 0.0)

        frame.loc[frame.Date.eq("2024-06-28"), "SPY"] = 85.01
        genuine_win = calculator.explore(frame).set_index("Period")
        self.assertEqual(genuine_win.at["Selection", "Lookback"], 50)
        self.assertAlmostEqual(
            genuine_win.at["Selection", "Rule return %"], 100 * (85.01 / 85 - 1)
        )
        self.assertAlmostEqual(
            genuine_win.at["Untouched test", "Rule return %"], 100 * (75 / 85.01 - 1)
        )

    def test_terminal_fee_drag_can_be_smaller_than_cash_fees_on_losing_path(self):
        rows = lesson(96).terminal_case()
        np.testing.assert_allclose(rows["Gross ending wealth"], [120, 80])
        np.testing.assert_allclose(rows["Net ending wealth"], [118.8, 79.2])
        np.testing.assert_allclose(rows["Cash fees"], [1, 1])
        np.testing.assert_allclose(rows["Foregone P&L"], [0.2, -0.2])
        np.testing.assert_allclose(
            rows["Terminal gap"], rows["Cash fees"] + rows["Foregone P&L"]
        )

    def test_same_var_coverage_can_hide_a_larger_breach(self):
        rows = lesson(98).severity_case()
        self.assertEqual(rows["Evaluated sessions"].tolist(), [20, 20])
        self.assertEqual(rows["Exceptions"].tolist(), [1, 1])
        np.testing.assert_allclose(rows["Exception rate %"], [5, 5])
        np.testing.assert_allclose(rows["Frozen threshold %"], [1, 1])
        np.testing.assert_allclose(rows["Worst loss %"], [1.1, 5])
        np.testing.assert_allclose(rows["Largest excess pp"], [0.1, 4])

    def test_var_including_current_loss_can_hide_the_breach_at_constant_window_size(
        self,
    ):
        run = lesson(98).cutoff_case
        rows = run().set_index("Window")
        expected = ["First history row", "Last history row", "History observations"]
        self.assertEqual(rows[expected].values.tolist(), [[1, 126, 126], [2, 127, 126]])
        self.assertEqual(rows["Scored loss %"].tolist(), [50, 50])
        self.assertEqual(rows["Threshold %"].tolist(), [37.5, 50])
        self.assertEqual(rows["Strict breach"].tolist(), [True, False])
        changed = run(0.25).set_index("Window")
        self.assertEqual(changed["Threshold %"].tolist(), [37.5, 43.75])
        self.assertEqual(changed["Strict breach"].tolist(), [False, False])

    def test_var_transitions_distinguish_clustering_at_the_same_coverage(self):
        run = lesson(98).transitions
        hits = pd.DataFrame(
            {
                "cluster": [False, False, True, True, False, False],
                "isolated": [False, True, False, True, False, False],
                "never": [False] * 6,
            }
        )
        valid = pd.DataFrame(True, index=hits.index, columns=hits.columns)
        result = run(hits, valid)
        self.assertEqual(hits.sum().tolist(), [2, 2, 0])
        self.assertEqual(result["Pairs after breach"].tolist(), [2, 2, 0])
        self.assertEqual(result["Breaches after breach"].tolist(), [1, 0, 0])
        self.assertAlmostEqual(result["Breach after breach %"].at["cluster"], 50)
        self.assertEqual(result["Breach after breach %"].at["isolated"], 0)
        self.assertTrue(pd.isna(result["Breach after breach %"].at["never"]))
        valid.loc[2, "isolated"] = False
        result = run(hits, valid)
        self.assertEqual(result["Pairs after breach"].at["isolated"], 1)
        self.assertEqual(result["Pairs after nonbreach"].at["isolated"], 2)
        self.assertEqual(result["Breaches after breach"].at["isolated"], 0)

    def test_volatility_target_has_an_estimation_window_and_a_passive_control(self):
        f = panel({"SPY": [100.0] * 25})
        with self.assertRaises(ValueError):
            lesson(97).explore(f.iloc[:-1])
        out = lesson(97).explore(f).set_index("Policy")
        self.assertEqual(out["Evaluated returns"].tolist(), [2, 2])
        self.assertTrue(pd.isna(out.loc["Buy and hold", "Target %"]))
        self.assertEqual(out.loc["Capped target", "Target %"], 10)
        self.assertEqual(out["Realized vol %"].tolist(), [0.0, 0.0])
        self.assertEqual(out.loc["Capped target", "Mean sizing estimate %"], 0.0)
        self.assertEqual(out.loc["Capped target", "Zero-estimate days"], 2)
        self.assertEqual(out.loc["Capped target", "Leverage-needed days"], 0)
        self.assertTrue(pd.isna(out.loc["Buy and hold", "Leverage-needed days"]))

    def test_volatility_target_rejects_a_missing_spike_on_the_declared_calendar(self):
        calculator = lesson(97)
        dates = pd.bdate_range("2025-03-03", periods=26).strftime("%Y-%m-%d")
        closes = [100.0] * len(dates)
        closes[15], closes[-1] = 120.0, 90.0
        frame = pd.DataFrame({"Date": dates, "SPY": closes})
        incomplete = frame.drop(index=15)
        complete = calculator.explore(frame, expected_sessions=dates).set_index(
            "Policy"
        )
        unchecked = calculator.explore(incomplete).set_index("Policy")
        self.assertAlmostEqual(
            complete.at["Capped target", "Mean exposure %"], 10.8253175473
        )
        self.assertEqual(complete.at["Capped target", "Zero-estimate days"], 0)
        self.assertEqual(unchecked.at["Capped target", "Mean exposure %"], 100.0)
        self.assertEqual(unchecked.at["Capped target", "Zero-estimate days"], 2)
        with self.assertRaisesRegex(ValueError, "missing: 2025-03-24"):
            calculator.explore(incomplete, expected_sessions=dates)

    def test_identical_nonzero_returns_use_explicit_zero_volatility_fallback(self):
        lab = lesson(97)
        moves = pd.Series([-0.02, 0.01, -0.035, 0.002] + [0.001] * 22 + [-0.12])
        audit = lab.sizing(moves)
        self.assertTrue(audit.loc[26, "Zero estimate"])
        self.assertFalse(audit.loc[26, "Leverage needed"])
        self.assertEqual(audit.loc[26, "Asset estimate"], 0)
        self.assertEqual(audit.loc[26, "Exposure"], 1)
        changed = moves.copy()
        changed.iloc[-1] = 0.12
        pd.testing.assert_frame_equal(audit, lab.sizing(changed))
        case = lab.zero_case()
        self.assertEqual(case["Exposure %"].tolist(), [100, 0])
        self.assertEqual(case["Earned return %"].tolist(), [-12, 0])
        self.assertTrue((case["Estimate ends"] < case["Execution close"]).all())
        self.assertTrue((case["Execution close"] < case["Earned return ends"]).all())

    def test_volatility_sizing_discloses_cap_shortfall_and_lag(self):
        calculator = lesson(97)
        returns = pd.Series(np.resize([0.001, -0.001], 30))
        low = calculator.sizing(returns)
        self.assertEqual(low.index[0], 22)
        self.assertTrue(low["Leverage needed"].all())
        self.assertTrue(low.Exposure.eq(1).all())
        self.assertTrue(low["Managed estimate"].lt(0.10).all())
        changed = returns.copy()
        changed.loc[24] = 0.10
        after_shock = calculator.sizing(changed)
        pd.testing.assert_frame_equal(after_shock.loc[:25], low.loc[:25])
        self.assertFalse(after_shock.loc[26, "Leverage needed"])
        self.assertLess(after_shock.loc[26, "Exposure"], 1)
        self.assertAlmostEqual(after_shock.loc[26, "Managed estimate"], 0.10)

    def test_expectancy_charges_a_flat_execution_but_not_a_day_without_a_trade(self):
        run = lesson(53).fee_case
        ledger, summary, hurdle = run()
        self.assertEqual(ledger["Fee bp"].tolist(), [4, 4, 4, 4] + [0] * 6)
        self.assertEqual(ledger["Net bp"].tolist(), [8, 8, -14, -4] + [0] * 6)
        self.assertEqual(
            summary[["Nonflat wins", "Nonflat losses"]].values.tolist(),
            [[2, 1], [2, 2]],
        )
        self.assertEqual(summary["Mean per opportunity bp"].tolist(), [1.4, -0.2])
        self.assertEqual(hurdle, 3.5)
        self.assertEqual(run(hurdle)[0]["Net bp"].sum(), 0)

    def test_portfolio_logs_require_aggregating_simple_returns_first(self):
        rows = lesson(51).portfolio_log_case().set_index("Method")
        np.testing.assert_allclose(rows["Ending value on 100"], [156.25, 100, 100])
        np.testing.assert_allclose(
            rows["Log sum"], [2 * np.log1p(0.25), 0, 0], atol=1e-14
        )

    def test_compounding_cancels_a_round_trip_without_summing_returns(self):
        f = panel({"SPY": [100, 125, 100]})
        out = lesson(51).explore(f).iloc[0]
        self.assertAlmostEqual(out["Sum of daily %"], 5)
        self.assertAlmostEqual(out["Compounded %"], 0)
        self.assertAlmostEqual(out["From log sum %"], 0)
        with self.assertRaisesRegex(ValueError, "complete"):
            q.returns(f.assign(SPY=[100, np.nan, 100]))
        with self.assertRaisesRegex(ValueError, "unique"):
            q.prices(pd.concat([f, f.iloc[[-1]]]))

    def test_ewma_forecast_cannot_see_its_target(self):
        f = panel({"SPY": 100 + np.arange(40, dtype=float)})
        lab = lesson(61)
        old = lab.explore(f).iloc[-1]
        f.loc[39, "SPY"] *= 1.5
        new = lab.explore(f).iloc[-1]
        self.assertEqual(old["Forecast daily %"], new["Forecast daily %"])
        self.assertGreater(new["Absolute move %"], old["Absolute move %"])

    def test_risk_budget_checks_the_entire_covariance_and_reports_achieved_shares(self):
        lab = lesson(79)
        desired = np.array([0.5, 0.5])
        with self.assertRaisesRegex(ValueError, "symmetric"):
            lab.solve([[1, 0.8], [0, 1]], desired)
        with self.assertRaisesRegex(ValueError, "square"):
            lab.solve([[1, 0, 0], [0, 1, 0]], desired)
        with self.assertRaisesRegex(ValueError, "positive definite"):
            lab.solve([[1, 1], [1, 1]], desired)
        for unit in (1e-20, 1, 1e20):
            weights, achieved = lab.solve(
                unit * np.array([[1, 0.75], [0.75, 9]]), desired
            )
            np.testing.assert_allclose(weights, [0.75, 0.25])
            np.testing.assert_allclose(achieved, desired)
        case = lab.cap_case()
        np.testing.assert_allclose(
            case[["A capital %", "B capital %"]], [[75, 25], [60, 40]]
        )
        np.testing.assert_allclose(case[["A risk %", "B risk %"]], [[50, 50], [25, 75]])
        self.assertEqual(case["Equal budget met"].tolist(), [True, False])

    def test_equal_risk_budgets_reconcile_without_equal_capital(self):
        shocks = np.array([[0.02, 0.01], [0.02, -0.01], [-0.02, 0.01], [-0.02, -0.01]])
        prices = 100 * np.vstack([np.ones(2), (1 + shocks).cumprod(axis=0)])
        f = panel({"SPY": prices[:, 0], "TLT": prices[:, 1]})
        out = lesson(79).explore(f)
        np.testing.assert_allclose(out["Risk share %"], [50, 50], atol=1e-6)
        np.testing.assert_allclose(out["Capital %"], [100 / 3, 200 / 3])

    def test_pca_leader_can_flip_with_unchanged_top_two_projector(self):
        rows = lesson(77).near_tie_case()
        self.assertEqual(rows["PC1 leads"].dropna().tolist(), ["A, B", "C, D"])
        self.assertTrue(pd.isna(rows.loc[1, "PC1 leads"]))
        np.testing.assert_allclose(rows["PC1 explained %"], [40.025, 40, 40.025])
        np.testing.assert_allclose(rows["Top two explained %"], [80.025, 80, 80.025])
        np.testing.assert_allclose(rows["PC1–PC2 gap"], [0.001, 0, 0.001], atol=1e-12)
        np.testing.assert_allclose(rows["PC2–PC3 gap"], [1.2] * 3)
        np.testing.assert_allclose(rows["Projector distance"], [0] * 3, atol=1e-12)

    def test_fixed_equal_risk_shares_do_not_fix_total_volatility(self):
        rows = lesson(79).correlation_case()
        np.testing.assert_allclose(
            rows[["A capital %", "B capital %"]], [[75, 25], [75, 25], [50, 50]]
        )
        np.testing.assert_allclose(rows["Annual variance"], [0.0045, 0.0140625, 0.016])
        np.testing.assert_allclose(
            rows["Annual vol %"], [6.7082039325, 11.8585412256, 12.6491106407]
        )
        np.testing.assert_allclose(
            rows[["A risk share %", "B risk share %"]],
            [[50, 50], [50, 50], [-12.5, 112.5]],
        )
        np.testing.assert_allclose(
            rows[["A variance contribution", "B variance contribution"]].sum(axis=1),
            rows["Annual variance"],
        )
        self.assertAlmostEqual(rows.iloc[2]["A variance contribution"], -0.002)

    def test_tied_hrp_bisections_can_change_weights_without_changing_variance(self):
        rows = lesson(79).hrp_tie_case().set_index("Split")
        weights = ["A weight %", "B weight %", "C weight %"]
        risk = ["A risk share %", "B risk share %", "C risk share %"]
        a, c, equal = (
            rows.loc[label]
            for label in ("A | B, C", "C | B, A", "Equal-capital control")
        )
        np.testing.assert_allclose(
            a[weights].to_numpy(dtype=float), np.array([3, 2, 2]) * 100 / 7
        )
        np.testing.assert_allclose(
            c[weights].to_numpy(dtype=float), np.array([2, 2, 3]) * 100 / 7
        )
        np.testing.assert_allclose(rows["Variance"], [33 / 49, 33 / 49, 2 / 3])
        np.testing.assert_allclose(
            a[risk].to_numpy(dtype=float), np.array([5, 3, 3]) * 100 / 11
        )
        np.testing.assert_allclose(equal[risk].to_numpy(dtype=float), [100 / 3] * 3)
        self.assertAlmostEqual(c["Turnover vs A split %"], 100 / 7)

    def test_two_asset_min_variance_caps_can_bind_or_leave_the_optimum_unchanged(self):
        symbols = ["SPY", "TLT"]
        covariance = pd.DataFrame(
            [[0.09, 0.02], [0.02, 0.01]], index=symbols, columns=symbols
        )
        run = lesson(78).solve
        constrained = run(covariance).set_index("Model")
        self.assertEqual(constrained.at["Long only", "SPY %"], 0)
        self.assertAlmostEqual(constrained.at["Capped long only", "SPY %"], 30)
        self.assertAlmostEqual(constrained.at["Capped long only", "TLT %"], 70)
        self.assertEqual(
            constrained.at["Capped long only", "Limit clipping the optimum"], "TLT cap"
        )
        self.assertGreater(constrained.at["Capped long only", "Vol vs long only pp"], 0)
        equal = pd.DataFrame([[0.01, 0], [0, 0.01]], index=symbols, columns=symbols)
        interior = run(equal).set_index("Model")
        self.assertEqual(interior.at["Capped long only", "Vol vs long only pp"], 0)
        with self.assertRaisesRegex(ValueError, "cap from 50%"):
            run(equal, cap=0.49)

    def test_two_asset_min_variance_respects_labels_and_covariance_units(self):
        symbols = ["SPY", "TLT"]
        cov = pd.DataFrame([[0.09, 0.02], [0.02, 0.01]], index=symbols, columns=symbols)
        run = lesson(78).solve
        expected = run(cov)
        for candidate in (cov.iloc[::-1, ::-1], cov.iloc[::-1], cov.iloc[:, ::-1]):
            pd.testing.assert_frame_equal(run(candidate), expected)
        self.assertAlmostEqual(expected.loc[2, "Vol %"], 100 * np.sqrt(252 * 0.01))

        rescaled = run(cov * 1e-18)
        np.testing.assert_allclose(rescaled["SPY %"], expected["SPY %"])
        np.testing.assert_allclose(rescaled["Vol %"] / 1e-9, expected["Vol %"])

        for values, reason in (
            ([[1, 0.1], [0.2, 1]], "symmetric"),
            ([[1, 2], [2, 1]], "positive semidefinite"),
            ([[1, 1], [1, 1]], "curvature"),
            ([[1, np.inf], [np.inf, 1]], "finite"),
        ):
            with (
                self.subTest(values=values),
                self.assertRaisesRegex(ValueError, reason),
            ):
                run(pd.DataFrame(values, index=symbols, columns=symbols))

        opposite = pd.DataFrame([[1, -1], [-1, 1]], index=symbols, columns=symbols)
        self.assertEqual(run(opposite).loc[2, "Vol %"], 0)

    def test_constant_mix_wealth_gap_reconciles_allocation_and_compounding(self):
        f = panel({"A": [100, 200, 100, 150], "B": [100, 100, 100, 100]})
        run = lesson(72).explore
        after_reversal = run(f.iloc[:3]).iloc[-1]
        self.assertAlmostEqual(after_reversal["Mix minus hold"], 12.5)
        self.assertAlmostEqual(after_reversal["Cumulative allocation effect"], 12.5)
        self.assertAlmostEqual(after_reversal["Cumulative compounding effect"], 0)
        after_third = run(f).iloc[-1]
        self.assertAlmostEqual(after_third["Mix minus hold"], 15.625)
        self.assertAlmostEqual(after_third["Cumulative allocation effect"], 12.5)
        self.assertAlmostEqual(after_third["Cumulative compounding effect"], 3.125)
        equal = run(f.assign(B=f["A"]))
        np.testing.assert_allclose(equal["Mix minus hold"], 0, atol=1e-12)

    def test_daily_rebalance_paths_reject_missing_rebalance_sessions(self):
        run = lesson(72).explore
        dates = ["2025-03-03", "2025-03-04", "2025-03-05", "2025-03-06"]
        frame = pd.DataFrame(
            {"Date": dates, "A": [100.0, 200.0, 100.0, 100.0], "B": 100.0}
        )
        full = run(frame, expected_sessions=dates).iloc[-1]
        self.assertEqual(full["Constant mix"], 112.5)
        self.assertEqual(full["Buy and hold"], 100.0)
        missing = frame.drop(index=1)
        self.assertEqual(run(missing).iloc[-1]["Mix minus hold"], 0.0)
        with self.assertRaisesRegex(ValueError, "missing: 2025-03-04"):
            run(missing, expected_sessions=dates)

    def test_inverse_vol_ticker_duplication_changes_exposure_until_group_is_fixed(self):
        rows = lesson(73).duplicate_case()
        np.testing.assert_array_equal(rows["Tickers"], [2, 3, 3])
        np.testing.assert_allclose(rows["A group capital %"], [50, 200 / 3, 50])
        np.testing.assert_allclose(rows["A group variance share %"], [50, 80, 50])
        np.testing.assert_allclose(
            rows["Portfolio vol %"], [np.sqrt(50), 10 * np.sqrt(5) / 3, np.sqrt(50)]
        )

    def test_inverse_vol_weights_do_not_equalize_risk_in_a_correlated_basket(self):
        assets = ["A", "B", "C"]
        covariance = pd.DataFrame(
            np.array([[1, 1, 0], [1, 1, 0], [0, 0, 1]]) * 0.04,
            index=assets,
            columns=assets,
        )
        run = lesson(73).compare
        rows = run(covariance).set_index("Asset")
        np.testing.assert_allclose(rows["Inverse vol %"], [100 / 3] * 3)
        np.testing.assert_allclose(rows["Inverse-vol risk share %"], [40, 40, 20])
        np.testing.assert_allclose(rows["Equal-dollar risk share %"], [40, 40, 20])
        hedge = pd.DataFrame(
            [[0.04, -0.04], [-0.04, 0.04]], index=assets[:2], columns=assets[:2]
        )
        offset = run(hedge)
        self.assertEqual(offset["Inverse vol %"].tolist(), [50, 50])
        self.assertTrue(offset["Inverse-vol risk share %"].isna().all())

    def test_ulcer_index_separates_drawdown_persistence_from_severity(self):
        frame = panel(
            {
                "Short": [100, 90, 100, 100],
                "Long": [100, 90, 90, 90],
                "Always peak": [100, 101, 101, 102],
            }
        )
        rows = lesson(58).explore(frame).set_index("Asset")
        np.testing.assert_allclose(rows.loc[["Short", "Long"], "Max depth %"], [10, 10])
        np.testing.assert_allclose(
            rows.loc[["Short", "Long"], "Underwater RMS depth %"], [10, 10]
        )
        self.assertEqual(rows["Underwater marks"].tolist(), [1, 3, 0])
        self.assertEqual(rows["Underwater %"].tolist(), [25, 75, 0])
        np.testing.assert_allclose(rows["Ulcer index %"], [5, 10 * np.sqrt(0.75), 0])
        self.assertTrue(pd.isna(rows.at["Always peak", "Underwater RMS depth %"]))

    def test_tail_overlap_baseline_uses_observed_ties_not_the_nominal_decile(self):
        returns = pd.DataFrame(
            {
                "SPY": np.arange(10) / 100,
                "Peer": [0, 0, 0, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09],
                "Other": np.arange(9, -1, -1) / 100,
            }
        )
        rows = lesson(68).summarize(returns).set_index("Asset")
        peer = rows.loc["Peer"]
        self.assertEqual(peer["SPY tail days"], 1)
        self.assertEqual(peer["Tail days"], 3)
        self.assertEqual(peer["Joint days"], 1)
        self.assertAlmostEqual(peer["Conditional %"], 100)
        self.assertAlmostEqual(peer["Unconditional %"], 30)
        self.assertAlmostEqual(peer["Joint % of all days"], 10)
        self.assertAlmostEqual(peer["Independent joint days"], 0.3)
        self.assertAlmostEqual(peer["Joint vs independent"], 10 / 3)
        self.assertEqual(rows.at["Other", "Joint vs independent"], 0)
        self.assertTrue(pd.isna(rows.at["SPY", "Joint vs independent"]))

    def test_shared_regime_can_explain_pooled_tail_excess(self):
        report = lesson(68).regime_case().set_index("Scope")
        self.assertEqual(report.at["Pooled", "A tail days"], 20)
        self.assertEqual(report.at["Pooled", "B tail days"], 20)
        self.assertEqual(report.at["Pooled", "Joint days"], 4)
        self.assertAlmostEqual(report.at["Pooled", "Independent joint days"], 2)
        self.assertAlmostEqual(report.at["Pooled", "Joint vs independent"], 2)
        self.assertTrue(pd.isna(report.at["Calm", "Joint vs independent"]))
        self.assertAlmostEqual(report.at["Stressed", "Independent joint days"], 4)
        self.assertAlmostEqual(report.at["Sum by regime", "Independent joint days"], 4)
        self.assertAlmostEqual(report.at["Sum by regime", "Joint vs independent"], 1)

    def test_maximum_diversification_ratio_is_not_minimum_variance(self):
        lab = lesson(75)
        high, low = (row for _, row in lab.objective_case().iterrows())
        self.assertAlmostEqual(high["A capital %"], 75)
        self.assertAlmostEqual(low["A capital %"], 90)
        self.assertAlmostEqual(high["Diversification ratio"], np.sqrt(2))
        self.assertAlmostEqual(low["Diversification ratio"], np.sqrt(1.6))
        self.assertAlmostEqual(high["Vol %"], np.sqrt(112.5))
        self.assertAlmostEqual(low["Vol %"], np.sqrt(90))
        grid = lab.allocation_audit(np.diag([0.01, 0.09]), np.linspace(0, 1, 101), 100)
        self.assertAlmostEqual(
            grid.loc[grid["Diversification ratio"].idxmax(), "SPY weight %"], 75
        )
        self.assertAlmostEqual(grid.loc[grid["Vol %"].idxmin(), "SPY weight %"], 90)

    def test_finite_funded_trade_can_reverse_local_risk_estimate(self):
        exposure, path = lesson(74).funded_case()
        funded = exposure.set_index("Asset").loc["A"]
        self.assertLess(funded["Risk share %"], 0)
        self.assertAlmostEqual(funded["Funded shift estimate pp"], -0.033651, places=6)
        self.assertAlmostEqual(funded["Funded shift exact pp"], 0.022260, places=6)
        path = path.set_index("A purchase pp")
        vols = path["Portfolio vol %"]
        self.assertAlmostEqual(path.at[0.3, "A capital %"], 50)
        self.assertEqual(vols.idxmin(), 0.3)
        self.assertAlmostEqual(vols[0.6], vols[0.0])
        self.assertAlmostEqual(vols[1.0] - vols[0.0], funded["Funded shift exact pp"])

    def test_euler_risk_requires_a_consistent_covariance_matrix(self):
        run = lesson(74).decompose
        w = pd.Series({"A": 0.5, "B": 0.5})
        cov = pd.DataFrame([[0.04, 0.01], [0.01, 0.09]], index=w.index, columns=w.index)
        good = run(cov, w).set_index("Asset")
        self.assertLess(good.at["A", "Funded shift estimate pp"], 0)
        self.assertLess(good.at["A", "Funded shift exact pp"], 0)
        roundoff = cov.copy()
        roundoff.loc["A", "B"] = np.nextafter(0.01, np.inf)
        np.testing.assert_allclose(
            run(roundoff, w).set_index("Asset"), good, rtol=1e-12
        )
        asymmetric = cov.copy()
        asymmetric.loc["A", "B"], asymmetric.loc["B", "A"] = 0.05, -0.03
        with self.assertRaisesRegex(ValueError, "symmetric covariance"):
            run(asymmetric, w)
        indefinite = cov.copy()
        indefinite.loc["A", "B"] = indefinite.loc["B", "A"] = 0.10
        with self.assertRaisesRegex(ValueError, "positive semidefinite"):
            run(indefinite, w)

    def test_euler_risk_reconciles_and_funded_shift_uses_both_sides(self):
        assets = ["Risk", "Hedge"]
        cov = pd.DataFrame(
            [[0.04, -0.015], [-0.015, 0.01]], index=assets, columns=assets
        )
        w = pd.Series(0.5, index=assets)
        rows = lesson(74).decompose(cov, w).set_index("Asset")
        self.assertAlmostEqual(rows["Risk share %"].sum(), 100)
        self.assertAlmostEqual(
            rows["Vol contribution pp"].sum(), rows.at["Risk", "Portfolio vol %"]
        )
        self.assertLess(rows.at["Hedge", "Risk share %"], 0)
        new = pd.Series([0.49, 0.51], index=assets)
        original = np.sqrt(w @ cov @ w)
        self.assertAlmostEqual(
            rows.at["Hedge", "Funded shift exact pp"],
            100 * (np.sqrt(new @ cov @ new) - original),
        )
        self.assertAlmostEqual(
            rows.at["Hedge", "Funded shift estimate pp"],
            ((cov @ w)["Hedge"] - (cov @ w)["Risk"]) / original,
        )
        self.assertGreaterEqual(
            rows.at["Hedge", "Funded shift exact pp"],
            rows.at["Hedge", "Funded shift estimate pp"],
        )

    def test_downside_beta_is_not_a_ratio_of_mean_returns(self):
        returns = pd.DataFrame(
            {
                "SPY": [-0.03, -0.02, -0.01, 0.0, 0.02, 0.04],
                "QQQ": [-0.07, -0.05, -0.03, 0.01, 0.03, 0.07],
            }
        )
        run = lesson(69).summarize
        rows = run(returns).set_index("Subset")
        self.assertEqual(rows["Pairs"].tolist(), [3, 2, 1, 6])
        self.assertAlmostEqual(rows.at["Down", "Beta"], 2)
        self.assertAlmostEqual(rows.at["Down", "Mean return ratio"], 2.5)
        self.assertAlmostEqual(rows.at["Down", "SPY daily SD %"], 1)
        self.assertTrue(pd.isna(rows.at["Up", "Beta"]))
        self.assertTrue(pd.isna(rows.at["Flat", "Mean return ratio"]))
        returns.loc[:2, "SPY"] = -0.02
        constant = run(returns).set_index("Subset").loc["Down"]
        self.assertTrue(pd.isna(constant["Beta"]))
        self.assertEqual(constant["SPY daily SD %"], 0)

    def test_terminal_fee_drag_reconciles_when_foregone_growth_changes_sign(self):
        run = lesson(96).fee_bridge
        returns = pd.DataFrame({"SPY": [0.0, 0.0]}, index=["first", "second"])
        targets = pd.DataFrame(1.0, index=["first"], columns=returns.columns)
        for final_move in [0.25, 0.0, -0.25]:
            with self.subTest(final_move=final_move):
                returns.loc["second", "SPY"] = final_move
                book = q.account(returns, targets, cost_bps=100)
                cash, foregone = run(book, 100)
                self.assertAlmostEqual(cash, 1.0)
                self.assertAlmostEqual(foregone, final_move)
                terminal_gap = 100 * ((1 + book.Gross).prod() - (1 + book.Net).prod())
                self.assertAlmostEqual(cash + foregone, terminal_gap)

    def test_rolling_origin_fold_weighting_can_reverse_the_preferred_forecast(self):
        case = lesson(92).weighting_case().set_index("Equal weight given to")
        first_fold = np.mean(
            [abs((126 * 100 + k * 60) / (126 + k) - 60) for k in range(63)]
        )
        tail = 1000 + (126 * 100 + 63 * 60) / 189
        np.testing.assert_allclose(
            case["Expanding MAE bp"],
            [(63 * first_fold + tail) / 64, (first_fold + tail) / 2],
        )
        np.testing.assert_allclose(case["Zero MAE bp"], [(63 * 60 + 1000) / 64, 530])
        self.assertEqual(
            (case["Expanding MAE bp"] < case["Zero MAE bp"]).tolist(), [True, False]
        )

    def test_rolling_origin_keeps_an_uneven_tail_and_pools_predictions_not_folds(self):
        prices = np.full(191, 100.0)
        prices[-1] = 110.0
        f = panel({"SPY": prices})
        run = lesson(92).explore
        out = run(f)
        self.assertEqual(out["N"].tolist(), [63, 1])
        self.assertEqual(out["Fold status"].tolist(), ["Full", "Partial"])
        self.assertEqual(out["Pooled N"].tolist(), [63, 64])
        np.testing.assert_allclose(out["Expanding MAE bp"], [0, 1000])
        self.assertAlmostEqual(out["Pooled expanding MAE bp"].iloc[-1], 1000 / 64)
        self.assertAlmostEqual(out["Pooled zero MAE bp"].iloc[-1], 1000 / 64)
        self.assertNotAlmostEqual(out["Expanding MAE bp"].mean(), 1000 / 64)
        self.assertEqual(run(f.iloc[:128])["N"].tolist(), [1])
        with self.assertRaisesRegex(ValueError, "at least one later scored return"):
            run(f.iloc[:127])

    def test_purging_removes_labels_ending_on_the_test_boundary(self):
        f = panel({"SPY": 100 + np.arange(200)})
        out = lesson(93).explore(f)
        self.assertEqual(out["Purged"].tolist(), [1, 5, 21, 63])
        self.assertTrue(
            (out["Safe count"] + out["Purged"] == out["Candidate signals"]).all()
        )
        self.assertEqual(out["At boundary"].tolist(), [1, 1, 1, 1])
        self.assertEqual(out["Beyond boundary"].tolist(), [0, 4, 20, 62])
        self.assertEqual(out["Unavailable label"].tolist(), [0, 0, 0, 0])

    def test_purge_audit_keeps_pretest_signals_without_a_label(self):
        f = panel({"SPY": 100 + np.arange(8)})
        rows = lesson(93).explore(f).set_index("Horizon")
        self.assertEqual(
            rows.loc[
                5,
                [
                    "Candidate signals",
                    "Safe count",
                    "At boundary",
                    "Beyond boundary",
                    "Purged",
                    "Unavailable label",
                ],
            ].tolist(),
            [4, 0, 0, 3, 3, 1],
        )
        self.assertEqual(rows.at[21, "Unavailable label"], 4)
        self.assertTrue(
            (
                rows["Safe count"] + rows["Purged"] + rows["Unavailable label"]
                == rows["Candidate signals"]
            ).all()
        )

    def test_stateful_book_drifts_between_trades_and_charges_both_legs(self):
        returns = pd.DataFrame(
            {"A": [1.0, 0.0, 0.0], "B": [0.0, 0.0, 0.0]}, index=["a", "b", "c"]
        )
        targets = pd.DataFrame(0.5, index=["a", "c"], columns=returns.columns)
        out = q.account(returns, targets, cost_bps=10, trade_legs=True)
        np.testing.assert_allclose(out.Traded, [1.0, 0.0, 1 / 3])
        np.testing.assert_allclose(out.Bought, [1.0, 0.0, 1 / 6])
        np.testing.assert_allclose(out.Sold, [0.0, 0.0, 1 / 6])
        np.testing.assert_allclose(out.Bought + out.Sold, out.Traded)
        np.testing.assert_allclose(out.Net, [(1 - 0.001) * 1.5 - 1, 0, -0.001 / 3])

    def test_exact_funding_reconciles_cash_on_inception_rotation_and_exit(self):
        dates = pd.date_range("2025-01-06", periods=4).strftime("%Y-%m-%d")
        returns = pd.DataFrame(
            {"A": [0.0, 0.0, 0.0, 0.0], "B": [0.0, 0.0, 0.0, 0.0]}, index=dates
        )
        targets = pd.DataFrame(
            {"A": [1.0, 0.0, 0.0], "B": [0.0, 1.0, 0.0]}, index=dates[[0, 1, 3]]
        )
        book = q.account(
            returns, targets, cost_bps=100, trade_legs=True, exact_funding=True
        )
        share = 1 / 1.01
        rotation = 0.99 / 1.01
        np.testing.assert_allclose(book.Bought, [share, rotation, 0.0, 0.0], atol=2e-15)
        np.testing.assert_allclose(book.Sold, [0.0, 1.0, 0.0, 1.0], atol=2e-15)
        np.testing.assert_allclose(
            1 + book.Net, [share, rotation, 1.0, 0.99], atol=2e-15
        )
        np.testing.assert_allclose(-book.Net, 0.01 * book.Traded, atol=2e-15)
        np.testing.assert_allclose(
            [1, 0, 0, 0] + book.Sold - book.Bought - 0.01 * book.Traded,
            [0.0, 0.0, 0.0, 0.99],
            atol=2e-15,
        )
        pd.testing.assert_frame_equal(
            q.account(returns, targets, trade_legs=True),
            q.account(returns, targets, trade_legs=True, exact_funding=True),
        )

    def test_walkforward_funding_audit_preserves_signals_and_reconciles_actual_notional(
        self,
    ):
        lab = lesson(100)
        from practice_data import practice_frame

        frame = practice_frame(129)
        audit = lab.funding_audit(frame, cost_bps=100).set_index(
            ["Funding model", "Policy"]
        )
        ordinary = audit.loc["Turnover approximation"]
        funded = audit.loc["Cash-balanced orders"]
        timing = ["From (return end)", "Through", "Rebalances", "Gross %"]
        pd.testing.assert_frame_equal(ordinary[timing], funded[timing])
        ledger = lab.rebalance_ledger(frame, cost_bps=100, exact_funding=True)
        first = ledger.groupby("Policy").head(1)
        np.testing.assert_allclose(first["Traded notional per 100"], 100 / 1.01)
        np.testing.assert_allclose(first["Fee paid per 100"], 1 / 1.01)
        fees = ledger.groupby("Policy")["Fee paid per 100"].sum()
        pd.testing.assert_series_equal(
            fees,
            funded["Fees paid per 100"],
            check_names=False,
        )

    def test_walkforward_notional_uses_opening_wealth_not_only_target_turnover(self):
        lab = lesson(100)
        targets = pd.DataFrame({"SPY": [1.0, 0.0]}, index=["Entry", "Exit"])
        for move, expected in [(0.5, 248.5), (-0.5, 149.5)]:
            returns = pd.DataFrame({"SPY": [move, 0]}, index=targets.index)
            book = q.account(returns, targets, cost_bps=100)
            self.assertAlmostEqual(book.Traded.sum(), 2.0)
            self.assertAlmostEqual(
                lab.traded_notional((1 + book.Net).cumprod(), book.Traded), expected
            )

        returns = np.tile([0.012, -0.007, 0.004, -0.005], 25)
        frame = panel(
            {
                "SPY": 100 * (1 + returns).cumprod(),
                "TLT": 100 * (1 + returns / 2).cumprod(),
            }
        )
        report = lab.explore(frame, cost_bps=25)
        np.testing.assert_allclose(
            report["Fees paid per 100"], report["Traded notional per 100"] * 0.0025
        )
        np.testing.assert_allclose(report["One-way fee bp"], [25, 25])

    def test_walkforward_calendar_rejects_a_missing_spike_before_resizing(self):
        module = lesson(100)
        dates = pd.bdate_range("2024-01-02", periods=88).strftime("%Y-%m-%d").tolist()
        frame = pd.DataFrame(
            {
                "Date": dates,
                "SPY": [100.0, 101.0] * 44,
                "TLT": [100.0, 103.0] * 44,
            }
        )
        frame.loc[35, "SPY"] = 125.0
        missing = frame.drop(index=35)
        complete = module.rebalance_ledger(frame, expected_sessions=dates)
        unchecked = module.rebalance_ledger(missing)
        self.assertEqual(complete.iloc[0]["Effective return end"], dates[65])
        self.assertEqual(unchecked.iloc[0]["Effective return end"], dates[66])
        self.assertAlmostEqual(complete.iloc[0]["Target SPY %"], 41.600806, places=5)
        self.assertAlmostEqual(unchecked.iloc[0]["Target SPY %"], 74.817574, places=5)
        self.assertEqual(complete.iloc[1]["Target SPY %"], 50.0)
        self.assertEqual(unchecked.iloc[1]["Target SPY %"], 50.0)
        for run in (module.explore, module.rebalance_ledger):
            pd.testing.assert_frame_equal(
                run(frame), run(frame, expected_sessions=dates)
            )
            with self.assertRaisesRegex(ValueError, "missing: " + dates[35]):
                run(missing, expected_sessions=dates)
            with self.assertRaisesRegex(ValueError, "unexpected: " + dates[0]):
                run(frame, expected_sessions=dates[1:])

    def test_walkforward_rebalance_ledger_reconciles_both_archived_policies(self):
        import lab as harness

        module = lesson(100)
        ledger = harness.evaluate(
            module.__file__, module.fetch, module.rebalance_ledger
        )[0]
        report = harness.evaluate(module.__file__, module.fetch, module.explore)[
            0
        ].set_index("Policy")
        self.assertEqual(
            ledger.groupby("Policy").size().to_dict(), report["Rebalances"].to_dict()
        )
        for field, total in (
            ("Traded fraction", "Sum of traded fractions"),
            ("Traded notional per 100", "Traded notional per 100"),
            ("Fee paid per 100", "Fees paid per 100"),
        ):
            sums = ledger.groupby("Policy")[field].sum()
            np.testing.assert_allclose(sums.reindex(report.index), report[total])
        dates = [
            "Window first return end",
            "Window last return end",
            "Skipped return end",
            "Effective return end",
        ]
        first = ledger.iloc[:2]
        self.assertEqual(
            first[dates].values.tolist(),
            [
                ["2023-01-04", "2023-04-04", "2023-04-05", "2023-04-06"],
            ]
            * 2,
        )
        targets = [f"Target {asset} %" for asset in ("SPY", "QQQ", "TLT", "GLD")]
        np.testing.assert_allclose(
            first[targets],
            [
                [27.519789, 20.698142, 24.230216, 27.551853],
                [25, 25, 25, 25],
            ],
        )
        np.testing.assert_allclose(
            first[
                [
                    "Opening wealth per 100",
                    "Traded notional per 100",
                    "Fee paid per 100",
                ]
            ],
            [[100, 100, 0.10]] * 2,
        )

    def test_walkforward_liquidation_charges_current_risky_value_only(self):
        rows = lesson(100).liquidation_case().set_index("Endpoint")
        marked = rows.loc["Marked, still invested"]
        sold = rows.loc["Sold at final mark"]
        self.assertAlmostEqual(marked["Ending wealth"], 124.375)
        self.assertEqual(marked["Terminal sale fee"], 0)
        self.assertAlmostEqual(sold["Terminal sale notional"], 74.625)
        self.assertAlmostEqual(sold["Terminal sale fee"], 0.74625)
        self.assertAlmostEqual(sold["Ending wealth"], 123.62875)
        self.assertAlmostEqual(
            marked["Ending wealth"] - sold["Ending wealth"], sold["Terminal sale fee"]
        )

    def test_trade_signals_and_walkforward_weights_use_only_available_data(self):
        shock = np.tile([0.012, -0.007, 0.004, -0.005], 50)
        f = panel(
            {
                "SPY": 100 * (1 + shock).cumprod(),
                "TLT": 100 * (1 + np.roll(shock, 1) / 2).cumprod(),
            }
        )
        lab = lesson(100)
        with patch.object(q, "account", wraps=q.account) as book:
            lab.explore(f)
            before = book.call_args_list[0].args[1].iloc[0]
            f.loc[
                64:, "SPY"
            ] *= 1.25  # shock the embargo interval, just before first earned return
            lab.explore(f)
            after = book.call_args_list[2].args[1].iloc[0]
        pd.testing.assert_series_equal(before, after)
        signal = lesson(85).explore(
            panel({"SPY": 100 + np.r_[np.arange(28), np.arange(28)[::-1]]})
        )
        self.assertTrue(
            (
                signal["Decision"].shift(2).iloc[2:]
                == signal["Held for interval"].iloc[2:]
            ).all()
        )
