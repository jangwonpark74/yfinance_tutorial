"""Counterexamples for the equity-research desk: offline, with small known inputs."""

import unittest
from unittest.mock import patch

import pandas as pd
from test_advanced_labs import explore
from test_course import EXAMPLES, load


class EquityResearch(unittest.TestCase):
    def test_peer_premiums_do_not_treat_status_flags_as_dollar_amounts(self):
        from examples.practice_data import practice_frame

        for field in ("Close", "avg"):
            for flag in (True, False):
                frame = practice_frame(41).astype({field: object})
                aapl = frame["Ticker"].eq("AAPL")
                frame.loc[aapl, field] = flag
                out = explore(101, frame).set_index("Ticker")
                with self.subTest(field=field, flag=flag):
                    self.assertTrue(pd.isna(out.at["AAPL", "Forward P/E"]))
                    self.assertTrue(out["Premium %"].isna().all())
                    self.assertEqual(out.at["MSFT", "Forward P/E"], 25)
                    frame.loc[aapl, field] = 1
                    self.assertTrue(explore(101, frame)["Premium %"].notna().all())

    def test_scenarios_withhold_flagged_eps_and_reject_flagged_close(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(42)
        with self.assertRaisesRegex(ValueError, "positive MSFT close"):
            explore(102, frame.assign(Close=True))
        flagged = explore(102, frame.assign(low=True)).set_index("Case")
        self.assertTrue(pd.isna(flagged.at["Bear", "Implied USD"]))
        self.assertEqual(flagged.at["Base", "Implied USD"], 100)
        self.assertEqual(flagged.at["Bull", "Implied USD"], 150)
        real = explore(102, frame.assign(low=1)).set_index("Case")
        self.assertEqual(real.at["Bear", "Implied USD"], 20)

    def test_sales_and_margin_effects_reconcile_with_falling_operating_income(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(25)
        rows = explore(14, frame.iloc[::-1]).set_index("Fiscal end")
        year = rows.loc["2022-06-30"]
        self.assertAlmostEqual(year["Sales effect USD bn"], 5)
        self.assertAlmostEqual(year["Margin effect USD bn"], -6)
        self.assertAlmostEqual(year["Op income change USD bn"], -1)
        self.assertTrue(pd.isna(rows.at["2024-06-30", "Op income change USD bn"]))
        self.assertAlmostEqual(rows.at["2024-06-30", "Operating margin %"], 22)
        self.assertAlmostEqual(rows.at["2025-06-30", "Op income change USD bn"], 7)

    def test_operating_bridge_does_not_roll_a_changed_fiscal_end(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(25).iloc[:2].copy()
        frame["Fiscal end"] = ["2023-02-28", "2024-02-29"]
        result = explore(14, frame)
        self.assertTrue(result["Op income change USD bn"].isna().all())
        with self.assertRaisesRegex(ValueError, "unique observed"):
            explore(14, pd.concat([frame, frame.iloc[[0]]], ignore_index=True))

    def test_reported_operating_change_does_not_require_sales(self):
        frame = pd.DataFrame(
            {
                "Fiscal end": ["2023-06-30", "2024-06-30"],
                "TotalRevenue": pd.Series([120e9, 100e9], dtype="Float64"),
                "GrossProfit": [50e9, 40e9],
                "OperatingIncome": pd.Series([24e9, -1e9], dtype="Float64"),
            }
        )
        for invalid_sales in (0, pd.NA, -10, float("inf")):
            for year in (0, 1):
                with self.subTest(sales=invalid_sales, year=year):
                    case = frame.copy()
                    case.loc[year, "TotalRevenue"] = invalid_sales
                    result = explore(14, case).iloc[-1]
                    self.assertAlmostEqual(result["Op income change USD bn"], -25)
                    self.assertTrue(pd.isna(result["Sales effect USD bn"]))
                    self.assertTrue(pd.isna(result["Margin effect USD bn"]))
        frame.loc[0, "OperatingIncome"] = pd.NA
        self.assertTrue(pd.isna(explore(14, frame).iloc[-1]["Op income change USD bn"]))

    def test_convertible_inclusion_compares_both_numerator_and_denominator(self):
        rows = (
            load(EXAMPLES / "28_share_dilution.py").convertible_case().set_index("Case")
        )
        self.assertEqual(rows["Potential shares mn"].tolist(), [25] * 4)
        self.assertEqual(rows["Include?"].tolist(), [True, False, False, False])
        self.assertEqual(rows["If-converted EPS USD"].tolist(), [0.88, 1, 1.04, -0.72])
        self.assertEqual(
            rows["Illustrative diluted EPS USD"].tolist(), [0.88, 1, 1, -1]
        )

    def test_target_distance_bridge_separates_quote_and_target_changes(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(35)
        result = explore(24, frame.iloc[::-1]).set_index(["Snapshot date", "Statistic"])
        old = result.loc[("2025-02-03", "median")]
        new = result.loc[("2025-02-10", "median")]
        self.assertAlmostEqual(old["Distance %"], 20)
        self.assertTrue(pd.isna(old["Distance change pp"]))
        self.assertAlmostEqual(
            new["Distance change pp"], new["Distance %"] - old["Distance %"]
        )
        self.assertAlmostEqual(
            new["Distance change pp"], new["Quote effect pp"] + new["Target effect pp"]
        )
        self.assertLess(new["Quote effect pp"], 0)
        self.assertGreater(new["Target effect pp"], 0)
        self.assertLess(new["Distance change pp"], 0)

    def test_target_bridge_requires_comparable_snapshots_without_filling_missing_values(
        self,
    ):
        from examples.practice_data import practice_frame

        frame = practice_frame(35)
        with self.assertRaisesRegex(ValueError, "duplicate statistic"):
            explore(24, pd.concat([frame, frame.iloc[[0]]], ignore_index=True))
        frame.loc[0, "Current"] = 99
        with self.assertRaisesRegex(ValueError, "common share price"):
            explore(24, frame)
        frame.loc[0, "Current"] = 100
        prior_median = frame["Snapshot date"].eq("2025-02-03") & frame["Statistic"].eq(
            "median"
        )
        out = explore(24, frame.loc[~prior_median])
        median = out.loc[out["Statistic"].eq("median")].iloc[0]
        self.assertAlmostEqual(median["Distance %"], 100 * (126 / 110 - 1))
        self.assertTrue(pd.isna(median["Distance change pp"]))

    def test_sales_dispersion_distinguishes_agreement_from_insufficient_coverage(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(30)
        out = explore(19, frame).set_index("Horizon")
        self.assertEqual(out.at["0q", "Range / avg %"], 50)
        self.assertEqual(out.at["0y", "Range / avg %"], 0)
        self.assertTrue(pd.isna(out.at["+1q", "Range / avg %"]))
        self.assertEqual(out.at["+1q", "Range status"], "Fewer than two contributors")
        self.assertTrue(pd.isna(out.at["+1y", "Range / avg %"]))
        self.assertEqual(
            out.at["+1y", "Range status"], "Missing or inconsistent estimates"
        )

    def test_sales_dispersion_rejects_invalid_counts_and_unusable_bounds(self):
        frame = pd.DataFrame(
            {
                "Horizon": ["0q"] * 4,
                "low": [90, 90, 90, -1],
                "avg": [100, 100, float("inf"), 100],
                "high": [110] * 4,
                "numberOfAnalysts": [None, 2.5, 4, 4],
            }
        )
        result = explore(19, frame)
        self.assertTrue(result["Range / avg %"].isna().all())
        self.assertEqual(
            result["Range status"].tolist(),
            ["Missing or invalid contributor count"] * 2
            + ["Missing or inconsistent estimates"] * 2,
        )

    def test_surprise_excludes_an_early_observation_published_after_the_decision(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(33)
        out = explore(22, frame.iloc[::-1]).set_index("Quarter")
        self.assertAlmostEqual(out.at["2024-09-30", "EPS surprise"], 0.2)
        self.assertAlmostEqual(out.at["2024-12-31", "Surprise %"], 100 / 3)
        self.assertEqual(
            out.at["2025-03-31", "Vintage status"], "No consensus available by decision"
        )
        self.assertTrue(pd.isna(out.at["2025-03-31", "EPS surprise"]))
        self.assertTrue(pd.isna(out.at["2025-03-31", "Consensus observed"]))
        # A version first available exactly at the cutoff is eligible.
        frame.loc[1, "Consensus available"] = "2024-10-30T19:59:00Z"
        changed = explore(22, frame).set_index("Quarter")
        self.assertAlmostEqual(changed.at["2024-09-30", "EPS surprise"], -0.1)

    def test_surprise_missing_latest_forecast_is_not_backfilled(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(33)
        frame.loc[1, ["Consensus available", "epsEstimate"]] = [
            "2024-10-30T19:59:00Z",
            None,
        ]
        out = explore(22, frame).set_index("Quarter")
        self.assertEqual(
            out.at["2024-09-30", "Vintage status"], "Selected vintage has no estimate"
        )
        self.assertTrue(pd.isna(out.at["2024-09-30", "Surprise %"]))
        bad = frame.copy()
        bad.loc[0, "Consensus available"] = "2024-10-28T17:59:00Z"
        with self.assertRaisesRegex(ValueError, "available before"):
            explore(22, bad)
        bad = frame.copy()
        bad.loc[0, "Decision time"] = bad.loc[0, "Release time"]
        with self.assertRaisesRegex(ValueError, "decision must precede"):
            explore(22, bad)

    def test_surprise_uses_latest_eligible_correction_to_same_observation(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(33)
        correction = frame.iloc[[0]].assign(
            epsEstimate=1.9,
            **{
                "Consensus available": "2024-10-29T18:05:00Z",
            },
        )
        updated = pd.concat([correction, frame], ignore_index=True)
        row = explore(22, updated).set_index("Quarter").loc["2024-09-30"]
        self.assertAlmostEqual(row["EPS surprise"], 0.1)
        with self.assertRaisesRegex(ValueError, "duplicate consensus vintage"):
            explore(22, pd.concat([updated, correction], ignore_index=True))

    def test_timed_surprise_selects_consensus_and_retrospective_actual_separately(self):
        frame = pd.DataFrame(
            {
                "Quarter": ["2026-06-30"] * 2,
                "Consensus observed": ["2026-07-24T19:00Z", "2026-07-27T19:50Z"],
                "Consensus available": ["2026-07-24T19:01Z", "2026-07-27T20:05Z"],
                "Decision time": ["2026-07-27T19:59Z"] * 2,
                "Release time": ["2026-07-27T20:00Z"] * 2,
                "epsEstimate": [1.00, 1.30],
                "epsActual": [None, 1.20],
            }
        )
        row = explore(22, frame.iloc[::-1]).iloc[0]
        self.assertEqual(row["epsEstimate"], 1.00)
        self.assertEqual(row["epsActual"], 1.20)
        self.assertEqual(row["Consensus available"], "2026-07-24T19:01Z")
        self.assertAlmostEqual(row["EPS surprise"], 0.20)
        self.assertAlmostEqual(row["Surprise %"], 20.0)
        for tape in (frame.drop(columns="epsActual"), frame.assign(epsActual=None)):
            row = explore(22, tape).iloc[0]
            self.assertEqual(row["epsEstimate"], 1.00)
            self.assertTrue(
                row[["epsActual", "EPS surprise", "Surprise %"]].isna().all()
            )
        without_estimates = explore(22, frame.drop(columns="epsEstimate")).iloc[0]
        self.assertEqual(without_estimates["epsActual"], 1.20)
        self.assertEqual(
            without_estimates["Vintage status"], "Selected vintage has no estimate"
        )
        self.assertTrue(
            without_estimates[["epsEstimate", "EPS surprise", "Surprise %"]]
            .isna()
            .all()
        )
        with self.assertRaisesRegex(ValueError, "conflicting actual EPS"):
            explore(22, frame.assign(epsActual=[1.10, 1.20]))

    def test_surprise_fetch_preserves_actual_or_estimate_when_the_other_field_is_absent(
        self,
    ):
        module = load(EXAMPLES / "33_earnings_surprises.py")
        index = pd.to_datetime(["2026-09-30"])
        for known, missing in (
            ("epsActual", "epsEstimate"),
            ("epsEstimate", "epsActual"),
        ):
            provider = pd.DataFrame(
                {known: [4.50], "methodology": ["gaap"]}, index=index
            )
            with self.subTest(known=known), patch.object(module.yf, "Ticker") as ticker:
                history = ticker.return_value.get_earnings_history
                history.return_value = provider
                report = module.explore(module.fetch()).iloc[0]
                history.assert_called_once_with(methodology="gaap")
            self.assertEqual(report["Quarter"], "2026-09-30")
            self.assertEqual(report[known], 4.50)
            self.assertTrue(
                report[[missing, "EPS surprise", "Surprise %"]].isna().all()
            )

    def test_surprise_fetch_rejects_history_with_no_finite_eps(self):
        module = load(EXAMPLES / "33_earnings_surprises.py")
        for fields in (
            {"methodology": ["gaap"]},
            {"epsActual": [float("inf")], "epsEstimate": [None]},
        ):
            provider = pd.DataFrame(fields, index=pd.to_datetime(["2026-09-30"]))
            with (
                self.subTest(fields=fields),
                patch.object(module.yf, "Ticker") as ticker,
            ):
                ticker.return_value.get_earnings_history.return_value = provider
                with self.assertRaisesRegex(
                    ValueError, "no finite actual or estimated EPS"
                ):
                    module.fetch()

    def test_surprise_replay_keeps_usable_eps_when_the_other_side_is_unavailable(self):
        frame = pd.DataFrame({"Quarter": ["2025-12-31"], "epsActual": [1.2]})
        for bad in (None, "unavailable", float("inf"), True):
            with self.subTest(bad=bad):
                supplied = frame if bad is None else frame.assign(epsEstimate=bad)
                row = explore(22, supplied).iloc[0]
                self.assertEqual(row["epsActual"], 1.2)
                self.assertTrue(
                    row[["epsEstimate", "EPS surprise", "Surprise %"]].isna().all()
                )
        estimate_only = explore(
            22, frame.rename(columns={"epsActual": "epsEstimate"})
        ).iloc[0]
        self.assertEqual(estimate_only["epsEstimate"], 1.2)
        self.assertTrue(
            estimate_only[["epsActual", "EPS surprise", "Surprise %"]].isna().all()
        )

    def test_surprise_zero_estimate_keeps_only_dollar_result_without_archive(self):
        frame = pd.DataFrame(
            {"Quarter": ["2025-12-31"], "epsActual": [0.2], "epsEstimate": [0]}
        )
        row = explore(22, frame).iloc[0]
        self.assertAlmostEqual(row["EPS surprise"], 0.2)
        self.assertTrue(pd.isna(row["Surprise %"]))
        self.assertNotIn("Vintage status", row.index)

    def test_premium_excludes_self_and_needs_two_observable_peers(self):
        f = pd.DataFrame(
            {
                "Ticker": ["A", "B", "C"],
                "Session": ["2025-01-10"] * 3,
                "Horizon": "+1y",
                "Basis": "normalized USD",
                "Close": [100, 200, 600],
                "avg": [10, 10, 10],
            }
        )
        self.assertAlmostEqual(explore(101, f).iloc[0]["Premium %"], -75)
        f.loc[2, "avg"] = -1
        out = explore(101, f)
        self.assertTrue(out["Premium %"].isna().all())
        self.assertTrue(pd.isna(out.iloc[2]["Forward P/E"]))
        f.loc[2, "Session"] = "2025-01-09"
        with self.assertRaisesRegex(ValueError, "session"):
            explore(101, f)

    def test_peer_premium_can_flip_only_after_a_same_date_eps_revision(self):
        rows = load(EXAMPLES / "41_peer_valuation.py").vintage_case()
        self.assertEqual(rows["Known at close"].tolist(), [True, False])
        self.assertEqual(rows["A EPS USD"].tolist(), [10, 15])
        self.assertEqual(rows["A P/E"].tolist(), [30, 20])
        self.assertEqual(rows["Peer midpoint"].tolist(), [25, 25])
        self.assertAlmostEqual(rows.at[0, "Premium %"], 20)
        self.assertAlmostEqual(rows.at[1, "Premium %"], -20)

    def test_matching_but_invalid_peer_price_dates_are_rejected(self):
        frame = pd.DataFrame(
            {
                "Ticker": ["A", "B", "C"],
                "Session": "2025-02-30",
                "Horizon": "+1y",
                "Basis": "normalized USD",
                "Close": [270, 180, 300],
                "avg": 10,
            }
        )
        with self.assertRaisesRegex(ValueError, "valid price session"):
            explore(101, frame)

    def test_midpoint_premium_does_not_mean_above_both_peers(self):
        frame = pd.DataFrame(
            {
                "Ticker": ["A", "B", "C"],
                "Session": "2025-01-10",
                "Horizon": "+1y",
                "Basis": "normalized USD",
                "Close": [270, 180, 300],
                "avg": 10,
            }
        )
        result = explore(101, frame).set_index("Ticker")
        self.assertAlmostEqual(result.at["A", "Premium %"], 12.5)
        self.assertEqual(
            result.loc["A", ["Peer low P/E", "Peer high P/E"]].tolist(), [18, 30]
        )
        self.assertEqual(
            result["Peer range position"].tolist(),
            ["Within peer range", "Below both", "Above both"],
        )
        frame.loc[1, "Horizon"] = "0y"
        with self.assertRaisesRegex(ValueError, "horizon"):
            explore(101, frame)
        frame.loc[1, "Horizon"] = "+1y"
        frame.loc[1, "Basis"] = "GAAP USD"
        with self.assertRaisesRegex(ValueError, "basis"):
            explore(101, frame)

    def test_gap_budget_sizes_against_one_stress_but_does_not_cap_loss(self):
        lab = load(EXAMPLES / "45_paper_trade_ticket.py")
        rows = lab.gap_budget_case()
        self.assertEqual(rows["Shares"].tolist(), [11, 8])
        self.assertAlmostEqual(rows.at[0, "Loss at 94 USD"], 68.134)
        self.assertAlmostEqual(rows.at[1, "Loss at 94 USD"], 49.552)
        self.assertAlmostEqual(rows.at[1, "Loss at 90 USD"], 81.52)
        self.assertLess(rows.at[0, "Loss at 96 USD"], rows.at[0, "Budget USD"])
        self.assertGreater(rows.at[1, "Loss at 90 USD"], rows.at[1, "Budget USD"])
        self.assertEqual(lab.ticket_size(100, 94, 500, 50, 0.001), 4)

    def test_ticket_sizing_accepts_exact_limits_without_rounding_up(self):
        size = load(EXAMPLES / "45_paper_trade_ticket.py").ticket_size
        self.assertEqual(size(292.22, 267.78, 10_000, 50, 0.001), 2)
        self.assertEqual(size(292.22, 267.78, 10_000, 49.99, 0.001), 1)
        self.assertEqual(size(53.09, 50, 531.4309, 1_000, 0.001), 10)
        self.assertEqual(size(53.09, 50, 531.43, 1_000, 0.001), 9)
        with self.assertRaisesRegex(ValueError, "positive loss"):
            size(100, 100, 10_000, 50, 0)

    def test_breakout_ticket_requires_complete_bars_with_nullable_prices(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(45)
        fields = ["High", "Low", "Close"]
        typed = frame.astype(dict.fromkeys(fields, "Float64"))
        pd.testing.assert_frame_equal(explore(105, typed), explore(105, frame))
        for field in fields:
            for offset in (0, -6):
                invalid = typed.copy()
                invalid.at[typed.index[offset], field] = pd.NA
                with (
                    self.subTest(field=field, offset=offset),
                    self.assertRaisesRegex(ValueError, "21 valid, positive daily bars"),
                ):
                    explore(105, invalid)

    def test_dated_share_counts_change_basic_eps_with_same_ending_shares(self):
        from datetime import date

        lab = load(EXAMPLES / "43_payout_funding.py")
        segments, summary = lab.eps_timing_case()
        self.assertEqual(
            segments.loc[segments.Case.eq("Issue first"), "Days"].tolist(),
            [90, 183, 92],
        )
        self.assertEqual(summary["Share-days m"].tolist(), [36500, 37870, 33295])
        self.assertEqual(summary["Ending shares m"].tolist(), [100, 95, 95])
        self.assertAlmostEqual(summary.at[1, "Basic EPS USD"], 200 * 365 / 37870)
        self.assertAlmostEqual(summary.at[2, "Basic EPS USD"], 200 * 365 / 33295)
        self.assertAlmostEqual(summary.at[1, "Ending-share EPS proxy USD"], 200 / 95)
        self.assertEqual(
            summary.at[1, "Ending-share EPS proxy USD"],
            summary.at[2, "Ending-share EPS proxy USD"],
        )

        start, end = date(2028, 1, 1), date(2029, 1, 1)
        path = lab.share_segments(start, end, 100, [(start, -10)])
        self.assertEqual(path["Days"].tolist(), [366])
        self.assertEqual(path["Shares m"].tolist(), [90])
        with self.assertRaisesRegex(ValueError, "effective dates"):
            lab.share_segments(start, end, 100, [(end, -10)])

    def test_buyback_eps_accretion_does_not_imply_value_accretion(self):
        rows = load(EXAMPLES / "43_payout_funding.py").repurchase_value_case()
        self.assertEqual(rows["End shares m"].tolist(), [95, 96, 97.5])
        self.assertTrue(rows["Post-buyback EPS USD"].gt(rows["Starting EPS USD"]).all())
        worth = rows["Post-buyback value USD/share"]
        self.assertAlmostEqual(worth.iloc[0], 2400 / 95)
        self.assertAlmostEqual(worth.iloc[1], 25)
        self.assertAlmostEqual(worth.iloc[2], 2400 / 97.5)
        self.assertGreater(worth.iloc[0], 25)
        self.assertLess(worth.iloc[2], 25)

    def test_joint_valuation_changes_at_fixed_eps_and_multiple_marginals(self):
        states, report = load(EXAMPLES / "42_price_scenarios.py").joint_case()
        self.assertEqual(states["Implied USD"].tolist(), [80, 120, 120, 180])
        for pairing in report["Pairing"]:
            for marginal in ("EPS USD", "P/E"):
                self.assertEqual(
                    states.groupby(marginal)[pairing].sum().tolist(), [0.5, 0.5]
                )
        self.assertEqual(report["Product of means USD"].tolist(), [125] * 3)
        self.assertEqual(report["Covariance USD"].tolist(), [5, -5, 0])
        self.assertEqual(report["Weighted price USD"].tolist(), [130, 120, 125])
        self.assertEqual(report["Below close %"].tolist(), [50, 100, 75])
        pd.testing.assert_series_equal(
            report["Product of means USD"] + report["Covariance USD"],
            report["Weighted price USD"],
            check_names=False,
        )

    def test_valuation_cases_keep_assumptions_separate_from_observations(self):
        f = pd.DataFrame(
            [
                {
                    "Ticker": "MSFT",
                    "Horizon": "+1y",
                    "Basis": "normalized USD",
                    "Session": "2025-01-10",
                    "Close": 100,
                    "low": 3,
                    "avg": 4,
                    "high": None,
                }
            ]
        )
        out = explore(102, f).set_index("Case")
        self.assertEqual(out.at["Base", "Implied USD"], 100)
        self.assertEqual(out.at["Bear", "Price gap %"], -40)
        self.assertTrue(pd.isna(out.at["Bull", "Price gap %"]))

    def test_valuation_case_labels_require_usable_estimates_in_order(self):
        f = pd.DataFrame(
            [
                {
                    "Ticker": "MSFT",
                    "Horizon": "+1y",
                    "Basis": "normalized USD",
                    "Session": "2025-01-10",
                    "Close": 100,
                    "low": 3,
                    "avg": 4,
                    "high": 5,
                }
            ]
        )
        for edited in (
            f.assign(low=10, high=2),
            f.assign(avg=6),
            f.assign(low=10, avg=None),
        ):
            with self.subTest(snapshot=edited.to_dict("records")):
                with self.assertRaisesRegex(ValueError, "low <= average <= high"):
                    explore(102, edited)
        self.assertEqual(
            explore(102, f.assign(low=4, high=4))["Implied USD"].tolist(),
            [80, 100, 120],
        )
        partial = explore(102, f.assign(avg=None)).set_index("Case")
        self.assertEqual(partial.at["Bear", "Implied USD"], 60)
        self.assertEqual(partial.at["Bull", "Implied USD"], 150)
        self.assertTrue(partial["Change from base USD"].isna().all())

    def test_valuation_scenario_delta_reconciles_eps_multiple_and_interaction(self):
        f = pd.DataFrame(
            [
                {
                    "Ticker": "MSFT",
                    "Horizon": "+1y",
                    "Basis": "normalized USD",
                    "Session": "2025-01-10",
                    "Close": 80,
                    "low": 3,
                    "avg": 4,
                    "high": 5,
                }
            ]
        )
        cases = explore(102, f).set_index("Case")
        parts = ["EPS effect USD", "Multiple effect USD", "Interaction USD"]
        self.assertEqual(cases.loc["Bull", parts].tolist(), [25, 20, 5])
        self.assertEqual(cases.loc["Bear", parts].tolist(), [-25, -20, 5])
        self.assertEqual(cases["Change from base USD"].tolist(), [-40, 0, 50])
        self.assertEqual(cases[parts].sum(axis=1).tolist(), [-40, 0, 50])
        cases = explore(102, f.assign(avg=0)).set_index("Case")
        self.assertTrue(cases[parts + ["Change from base USD"]].isna().all().all())
        self.assertEqual(cases.at["Bull", "Implied USD"], 150)

    def test_equal_buyback_and_issue_cash_can_increase_or_decrease_shares(self):
        module = load(next(EXAMPLES.glob("43_*.py")))
        rows = module.share_count_case()
        self.assertEqual(rows["Net cash buyback USD m"].tolist(), [0, 0, 0])
        self.assertEqual(rows["Issued shares m"].tolist(), [5, 4, 2.5])
        self.assertEqual(rows["Repurchased shares m"].tolist(), [4, 4, 4])
        self.assertEqual(rows["End shares m"].tolist(), [101, 100, 98.5])
        missing = module.share_count_bridge(rows.assign(**{"Issue USD/share": 0.0}))
        self.assertTrue(missing["End shares m"].isna().all())
        self.assertEqual(missing["Net cash buyback USD m"].tolist(), [0, 0, 0])

    def test_zero_cash_amount_does_not_need_a_transaction_price(self):
        module = load(next(EXAMPLES.glob("43_*.py")))
        rows = module.zero_cash_case()
        self.assertEqual(rows["Repurchased shares m"].tolist(), [4, 4, 4])
        self.assertEqual(rows["Net cash buyback USD m"].iloc[:2].tolist(), [100, 0])
        self.assertEqual(rows["Issued shares m"].iloc[0], 0)
        self.assertEqual(rows["End shares m"].iloc[0], 96)
        self.assertTrue(rows["End shares m"].iloc[1:].isna().all())
        self.assertTrue(pd.isna(rows["Net cash buyback USD m"].iloc[-1]))
        f = pd.DataFrame(
            {
                "Begin shares m": [100.0] * 4,
                "Issue USD m": [0, 0, 0, 0],
                "Buyback USD m": [0.0, -10.0, float("inf"), 200.0],
                "Issue USD/share": [pd.NA] * 4,
                "Buyback USD/share": [None, 1, 1, 1],
            }
        )
        check = module.share_count_bridge(f)
        self.assertEqual(check["End shares m"].iloc[0], 100)
        self.assertTrue(check["End shares m"].iloc[1:].isna().all())
        self.assertTrue(check["Net cash buyback USD m"].iloc[1:3].isna().all())

    def test_payout_and_share_bridge_do_not_turn_flags_into_numbers(self):
        module = load(next(EXAMPLES.glob("43_*.py")))
        trades = pd.DataFrame(
            {
                "Begin shares m": [100] * 5,
                "Issue USD m": [0, 0, 0, 0, False],
                "Issue USD/share": [None] * 5,
                "Buyback USD m": [40, 40, 0, False, 40],
                "Buyback USD/share": [True, "20", False, "20", "20"],
            }
        )
        shares = module.share_count_bridge(trades)
        self.assertEqual(
            shares["Net cash buyback USD m"].iloc[:3].tolist(), [40, 40, 0]
        )
        self.assertTrue(shares["Net cash buyback USD m"].iloc[3:].isna().all())
        self.assertTrue(pd.isna(shares.at[0, "Repurchased shares m"]))
        self.assertEqual(shares["Repurchased shares m"].iloc[1:3].tolist(), [2, 0])
        self.assertTrue(pd.isna(shares.at[3, "Repurchased shares m"]))
        self.assertTrue(pd.isna(shares.at[4, "Issued shares m"]))
        self.assertTrue(shares.loc[[0, 3, 4], "End shares m"].isna().all())
        self.assertEqual(shares["End shares m"].iloc[1:3].tolist(), [98, 100])
        statements = pd.DataFrame(
            {
                "Fiscal end": ["2024-12-31", "2025-12-31"],
                "FreeCashFlow": ["6000000000", "6000000000"],
                "CashDividendsPaid": [-4e9, -4e9],
                "RepurchaseOfCapitalStock": [False, 0],
            }
        )
        payout = module.explore(statements)
        self.assertEqual(payout["After dividend USD bn"].tolist(), [2, 2])
        self.assertTrue(pd.isna(payout.at[0, "Cash left USD bn"]))
        self.assertEqual(payout.at[1, "Cash left USD bn"], 2)

    def test_zero_buybacks_are_observed_but_unknown_buybacks_are_not(self):
        f = pd.DataFrame(
            {
                "Fiscal end": ["2023", "2024", "2025"],
                "FreeCashFlow": [6e9] * 3,
                "CashDividendsPaid": [-4e9] * 3,
                "RepurchaseOfCapitalStock": [0, None, -3e9],
            }
        )
        out = explore(103, f).set_index("Fiscal end")
        self.assertAlmostEqual(out.at["2023", "Cash left USD bn"], 2)
        self.assertTrue(pd.isna(out.at["2024", "Cash left USD bn"]))
        self.assertAlmostEqual(out.at["2025", "Cash left USD bn"], -1)

    def test_payout_coverage_keeps_real_zero_and_withholds_unusable_amounts(self):
        f = pd.DataFrame(
            {
                "Fiscal end": ["A", "B", "C", "D", "E"],
                "FreeCashFlow": [6e9, 6e9, float("inf"), -3e9, 6e9],
                "CashDividendsPaid": [-4e9, -4e9, -4e9, 0, 4e9],
                "RepurchaseOfCapitalStock": [float("-inf"), "unavailable", 0, 0, -1e9],
            }
        )
        out = explore(103, f).set_index("Fiscal end")
        self.assertEqual(out.loc[["A", "B"], "After dividend USD bn"].tolist(), [2, 2])
        self.assertTrue(out.loc[["A", "B"], "Buybacks USD bn"].isna().all())
        self.assertTrue(out.loc[["A", "B", "C", "E"], "Cash left USD bn"].isna().all())
        self.assertEqual(out.at["C", "Buybacks USD bn"], 0)
        self.assertEqual(out.at["D", "Cash left USD bn"], -3)
        self.assertEqual(out.at["E", "Buybacks USD bn"], 1)
        missing = explore(103, f.drop(columns="RepurchaseOfCapitalStock"))
        self.assertTrue(missing["Cash left USD bn"].isna().all())

    def test_after_close_beat_can_gap_down_and_missing_open_is_not_bridged(self):
        f = pd.DataFrame(
            {
                "Date": ["2025-01-10", "2025-01-13", "2025-01-14"],
                "Event time": [
                    "2025-01-10T16:05:00-05:00",
                    "2025-01-13T08:00:00-05:00",
                    None,
                ],
                "EPS Estimate": [1, 2, None],
                "Reported EPS": [1.1, 2.2, None],
                "MSFT Close": [100, 100, 100],
                "MSFT Open": [100, 98, 110],
                "QQQ Close": [100, 101, 101],
                "QQQ Open": [100, 101, 101],
            }
        )
        out = explore(104, f)
        self.assertEqual(len(out), 1)
        self.assertAlmostEqual(out.iloc[0]["Relative gap pp"], -3)
        self.assertAlmostEqual(out.iloc[0]["EPS surprise %"], 10)
        f.loc[1, "MSFT Open"] = None
        self.assertTrue(pd.isna(explore(104, f).iloc[0]["Relative gap pp"]))

    def test_market_model_can_reverse_the_relative_earnings_gap_sign(self):
        module = load(next(EXAMPLES.glob("44_*.py")))
        fit, event = module.market_model_case()
        self.assertEqual(fit.index.tolist(), [-4, -3, -2, -1])
        self.assertEqual(fit["Benchmark overnight %"].tolist(), [-2, -1, 1, 2])
        self.assertEqual(fit["Stock overnight %"].tolist(), [-2.9, -1.7, 1.7, 2.9])
        for label, expected in {
            "Stock overnight %": -4,
            "Benchmark overnight %": -3,
            "One-for-one relative gap pp": -1,
            "Fitted intercept %": 0,
            "Fitted beta": 1.5,
            "Model-implied stock gap %": -4.5,
            "Event residual pp": 0.5,
        }.items():
            with self.subTest(label=label):
                self.assertAlmostEqual(event[label], expected)

    def test_earnings_timestamp_belongs_to_the_exchange_session_not_just_its_hour(self):
        from examples.practice_data import practice_frame

        f = practice_frame(44)
        actual = explore(104, f)
        f.loc[0, "Event time"] = "2025-02-03T21:05:00Z"  # 16:05 in New York
        pd.testing.assert_frame_equal(explore(104, f), actual)
        for wrong in ("2025-02-04T16:05:00-05:00", "2025-02-03T16:05:00"):
            f.loc[0, "Event time"] = wrong
            with (
                self.subTest(clock=wrong),
                self.assertRaisesRegex(ValueError, "session|offset"),
            ):
                explore(104, f)

    def test_earnings_early_close_and_missing_scheduled_open(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(44)
        friday = frame["Date"].eq("2025-11-28")
        out = explore(104, frame).set_index("Date")
        self.assertAlmostEqual(out.at["2025-11-28", "Relative gap pp"], 2)
        self.assertEqual(out.at["2025-11-28", "Next session"], "2025-12-01")
        self.assertEqual(out.at["2025-11-28", "Gap status"], "Calculated")
        no_monday = frame.loc[frame["Date"].ne("2025-12-01")].copy()
        gap = explore(104, no_monday).set_index("Date").loc["2025-11-28"]
        self.assertEqual(gap["Next session"], "2025-12-01")
        self.assertEqual(gap["Gap status"], "Missing scheduled opening row")
        self.assertTrue(pd.isna(gap["Relative gap pp"]))
        frame.loc[friday, "Event time"] = "2025-11-28T12:55:00-05:00"
        self.assertNotIn("2025-11-28", explore(104, frame)["Date"].tolist())

    def test_earnings_at_same_timestamp_does_not_establish_after_close_order(self):
        from examples.practice_data import practice_frame

        f = practice_frame(44)
        date = "2025-11-28"
        friday = f["Date"].eq(date)
        expected = explore(104, f).set_index("Date").loc[date, "EPS surprise %"]
        f.loc[friday, "Event time"] = "2025-11-28T18:00:00Z"
        for tape in (f, f.loc[f["Date"].ne("2025-12-01")]):
            row = explore(104, tape).set_index("Date").loc[date]
            self.assertEqual(row["Gap status"], "Release/close order unresolved")
            self.assertEqual(row["Next session"], "2025-12-01")
            self.assertEqual(row["EPS surprise %"], expected)
            self.assertTrue(
                row[["MSFT gap %", "QQQ gap %", "Relative gap pp"]].isna().all()
            )
        f.loc[friday, "Event time"] = "2025-11-28T18:00:01Z"
        row = explore(104, f).set_index("Date").loc[date]
        self.assertEqual(row["Gap status"], "Calculated")
        self.assertAlmostEqual(row["Relative gap pp"], 2)

    def test_earnings_rejects_incomplete_or_inconsistent_supplied_calendar(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(44)
        with self.assertRaisesRegex(ValueError, "provide both"):
            explore(104, frame.drop(columns="Session close"))
        for key, value in (
            ("Next scheduled session", None),
            ("Next scheduled session", "2025-11-28"),
            ("Next scheduled session", "2025-11-31"),
            ("Session close", "2025-11-29T13:00:00-05:00"),
        ):
            with (
                self.subTest(key=key, value=value),
                self.assertRaisesRegex(ValueError, "session"),
            ):
                amended = frame.copy()
                amended.loc[amended["Date"].eq("2025-11-28"), key] = value
                explore(104, amended)

    def test_earnings_schedule_cannot_skip_an_observed_session(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(44).iloc[::-1].copy()
        friday = frame["Date"].eq("2025-11-28")
        monday = frame["Date"].eq("2025-12-01")
        frame.loc[friday, "Next scheduled session"] = "2025-12-02"
        with self.assertRaisesRegex(ValueError, "skips observed session 2025-12-01"):
            explore(104, frame)
        # An unusable Monday open does not turn Tuesday into the next session.
        frame.loc[monday, ["MSFT Open", "QQQ Open"]] = None
        with self.assertRaisesRegex(ValueError, "skips observed session 2025-12-01"):
            explore(104, frame)

    def test_ticket_is_cash_capped_and_gap_loss_can_exceed_planned_loss(self):
        f = pd.DataFrame(
            {
                "Date": pd.bdate_range("2025-01-01", periods=21).strftime("%Y-%m-%d"),
                "High": [100.03] * 21,
                "Low": [99.97] * 21,
                "Close": [100.0] * 21,
            }
        )
        out = explore(105, f).set_index("Exit case")
        stop = out.loc["At stop"]
        self.assertEqual(stop["Shares"], 99)
        self.assertGreater(out.at["At target", "Net P/L USD"], 0)
        self.assertLess(out.at["Gap through stop", "Net P/L USD"], stop["Net P/L USD"])
        self.assertLessEqual(-stop["Net P/L USD"], stop["Risk budget USD"])
        no_trade = explore(105, f.assign(High=100.01, Low=99.99))
        self.assertTrue(no_trade["Shares"].eq(0).all())
        f.loc[10, "Low"] = None
        with self.assertRaises(ValueError):
            explore(105, f)
