"""Small numerical counterexamples for the new tracks; no Yahoo requests."""

import unittest

import pandas as pd
from test_course import EXAMPLES, load, original_example

from examples.practice_data import practice_frame


def explore(n, frame):
    return load(original_example(n)).explore(frame.copy())


class AdvancedLabs(unittest.TestCase):
    def test_eps_roster_can_raise_consensus_while_incumbents_cut(self):
        module = load(next(EXAMPLES.glob("31_*.py")))
        old, new, first, second = module.contributor_fixture()
        audit = module.contributor_bridge(old, new, first, second)
        self.assertEqual(
            [audit[k] for k in ("Earlier N", "Later N", "Matched N")], [3, 3, 2]
        )
        self.assertAlmostEqual(audit["Earlier mean"], 4)
        self.assertAlmostEqual(audit["Later mean"], 5)
        self.assertAlmostEqual(audit["Earlier matched mean"], 3)
        self.assertAlmostEqual(audit["Later matched mean"], 2.8)
        for key, expected in (("Exit", -1), ("Revision", -0.2), ("Entry", 2.2)):
            self.assertAlmostEqual(audit[key], expected)
        self.assertAlmostEqual(
            sum(audit[k] for k in ("Exit", "Revision", "Entry")),
            audit["Headline change"],
        )
        self.assertEqual(
            module.contributor_bridge(old, new.iloc[:-1], first, second), audit
        )
        separate = module.contributor_bridge(
            old, new.assign(ID=lambda f: "new-" + f.ID), first, second
        )
        self.assertEqual(separate["Matched N"], 0)
        self.assertAlmostEqual(separate["Headline change"], 1)
        self.assertIsNone(separate["Revision"])
        with self.assertRaisesRegex(ValueError, "one common"):
            module.contributor_bridge(old, new.assign(Currency="KRW"), first, second)

    def test_eps_bridge_does_not_drop_an_eligible_contributor_with_a_late_estimate(
        self,
    ):
        module = load(next(EXAMPLES.glob("31_*.py")))
        old, new, first, second = module.contributor_fixture()
        for label, panel, late_id in (("old", old, "C"), ("new", new, "D")):
            broken = panel.copy()
            broken.loc[broken["ID"].eq(late_id), "Available"] = "2026-05-15T12:00:01Z"
            prior, recent = (broken, new) if label == "old" else (old, broken)
            with (
                self.subTest(panel=label),
                self.assertRaisesRegex(
                    ValueError, f"no estimate by the cutoff.*{late_id}"
                ),
            ):
                module.contributor_bridge(prior, recent, first, second)

    def test_rolling_multiple_can_change_without_a_change_on_the_same_fiscal_year(self):
        module = load(next(EXAMPLES.glob("19_*.py")))
        prices, cutoffs, reports, tape = module.fiscal_fixture()
        audit = module.fiscal_roll(prices, cutoffs, reports, tape)
        self.assertEqual(
            (audit["Earlier fiscal end"], audit["Later fiscal end"]),
            ("2030-12-31", "2031-12-31"),
        )
        self.assertEqual(audit["Earlier rolling P/E"], 20)
        self.assertEqual(audit["Earlier fixed P/E"], 12.5)
        self.assertAlmostEqual(audit["Later fixed P/E"], 12.5)
        for key, expected in (
            ("Price effect", 2),
            ("Fiscal roll", -8.25),
            ("Revision", -1.25),
        ):
            self.assertAlmostEqual(audit[key], expected)
        tape.loc[1, "Available"] = "2031-02-01T12:00:01Z"
        withheld = module.fiscal_roll(prices, cutoffs, reports, tape)
        self.assertTrue(pd.isna(withheld["Fiscal roll"]))
        self.assertTrue(pd.isna(withheld["Earlier fixed P/E"]))
        self.assertEqual(withheld["Earlier rolling P/E"], 20)
        self.assertAlmostEqual(withheld["Later rolling P/E"], 12.5)

    def test_multiple_contraction_can_accompany_a_rising_price(self):
        module = load(next(EXAMPLES.glob("19_*.py")))
        rows = module.multiple_case().set_index("Case")
        active = rows.loc["Higher EPS"]
        self.assertEqual(active.iloc[:4].tolist(), [20, 22, 15, 16.5])
        self.assertAlmostEqual(active["Price move %"], 10)
        self.assertAlmostEqual(active["P/E move %"], -17.5)
        for label in ("Zero EPS", "Negative EPS"):
            row = rows.loc[label]
            self.assertEqual(row["Price-only P/E"], 22)
            self.assertAlmostEqual(row["Price move %"], 10)
            self.assertTrue(row[["EPS-only P/E", "End P/E", "P/E move %"]].isna().all())

    def test_weekly_aggregation_distinguishes_holiday_from_missing_planned_bar(self):
        module = load(next(EXAMPLES.glob("04_*.py")))
        bars, schedule = module.coverage_fixture()
        audit = module.explore(bars.iloc[::-1], schedule[::-1])
        self.assertEqual(audit["Week ending"].tolist(), ["2026-01-09", "2026-01-16"])
        self.assertEqual(audit["Sessions"].tolist(), [4, 4])
        self.assertEqual(audit["Expected sessions"].tolist(), [4, 5])
        fields = ["Open", "High", "Low", "Close", "Volume"]
        self.assertEqual(audit.loc[0, fields].tolist(), [100, 103, 99, 102, 400])
        self.assertTrue(audit.loc[1, fields].isna().all())
        self.assertEqual(module.explore(bars)["Volume"].tolist(), [400, 400])
        with self.assertRaisesRegex(ValueError, "outside"):
            module.explore(bars, schedule[1:])

    def test_weekly_schedule_keeps_all_missing_weeks_visible_without_fake_zero_volume(
        self,
    ):
        module = load(next(EXAMPLES.glob("04_*.py")))
        bars, schedule = module.coverage_fixture()
        empty = bars.iloc[:0]
        rows = module.explore(empty, schedule[::-1])
        self.assertEqual(rows["Week ending"].tolist(), ["2026-01-09", "2026-01-16"])
        self.assertEqual(rows["Expected sessions"].tolist(), [4, 5])
        self.assertEqual(rows["Sessions"].tolist(), [0, 0])
        self.assertEqual(
            rows["Session coverage"].tolist(), ["Missing scheduled bar"] * 2
        )
        fields = ["Open", "High", "Low", "Close", "Volume"]
        self.assertTrue(rows[fields].isna().to_numpy().all())
        with self.assertRaisesRegex(ValueError, "observed session dates"):
            module.explore(empty)

    def test_weekly_bar_waits_for_final_close_and_arrival_not_friday_label(self):
        rows = load(next(EXAMPLES.glob("04_*.py"))).availability_case()
        self.assertEqual(rows["Week ending"].tolist(), ["2026-01-09"] * 3)
        self.assertEqual(
            rows["As of (UTC)"].str[-5:].tolist(), ["17:59", "18:00", "18:04"]
        )
        self.assertEqual(
            rows["Status"].tolist(),
            ["Week still open", "Awaiting scheduled bar", "Ready"],
        )
        self.assertEqual(rows["Sessions"].tolist(), [3, 3, 4])
        self.assertEqual(rows["Expected sessions"].tolist(), [4, 4, 4])
        fields = ["Open", "High", "Low", "Close", "Volume"]
        self.assertTrue(rows.loc[:1, fields].isna().to_numpy().all())
        self.assertEqual(rows.loc[2, fields].tolist(), [100, 105, 99, 104, 450])

    def test_dividend_payment_transfers_receivable_without_double_counting_nav(self):
        rows = load(next(EXAMPLES.glob("02_*.py"))).settlement_case().set_index("Stage")
        self.assertEqual(rows["Cash $"].tolist(), [0, 0, 0, 4, 4])
        self.assertEqual(rows["Receivable $"].tolist(), [0, 4, 4, 0, 0])
        self.assertEqual(rows["NAV $"].tolist(), [200, 200, 206, 206, 204])
        self.assertEqual(rows.at["Ex-date", "Session return %"], 0)
        self.assertEqual(rows.at["Payment", "Session return %"], 0)
        self.assertAlmostEqual(rows.at["Last session", "Holding return %"], 2)

    def test_intrinsic_screen_distinguishes_mid_offer_and_stale_underlying(self):
        rows = load(next(EXAMPLES.glob("177_*.py"))).intrinsic_case().set_index("Case")
        self.assertEqual(rows["Marked intrinsic USD"].tolist(), [5, 9, 5])
        self.assertEqual(
            rows["Mid less marked intrinsic USD"].tolist(), [-0.5, -4.5, -1.5]
        )
        self.assertEqual(rows["Ask less marked intrinsic USD"].tolist(), [1, -3, -1])
        self.assertEqual(rows.at["Mid below intrinsic", "Usable ask gap USD"], 1)
        self.assertTrue(pd.isna(rows.at["Stale underlying", "Usable ask gap USD"]))
        self.assertEqual(rows.at["Ask below intrinsic", "Usable ask gap USD"], -1)

    def test_fcf_collection_timing_is_not_identified_by_reconciliation(self):
        rows = load(next(EXAMPLES.glob("27_*.py"))).collection_case().set_index("Case")
        self.assertEqual(rows["Rebuilt FCF USD bn"].tolist(), [7, 7, 7])
        self.assertEqual(rows["Difference USD bn"].tolist(), [0, 0, 0])
        counterfactual = rows["Original schedule FCF USD bn"]
        self.assertEqual(counterfactual.iloc[:2].tolist(), [7, 3])
        self.assertTrue(pd.isna(counterfactual.loc["Timing not supplied"]))

    def test_standalone_q3_cash_flow_preserves_only_supported_values(self):
        lab16 = load(next(EXAMPLES.glob("27_*.py")))
        rows = lab16.quarter_case().set_index(["Input", "Period"])
        self.assertEqual(rows.loc["Complete", "FCF USD bn"].tolist(), [16, 14, -2])
        missing = rows.loc["H1 capex missing"]
        self.assertEqual(missing.at["Nine months YTD", "FCF USD bn"], 14)
        self.assertEqual(missing.at["Q3 standalone", "Operating cash USD bn"], 6)
        self.assertTrue(
            missing.loc["Q3 standalone", ["Signed capex USD bn", "FCF USD bn"]]
            .isna()
            .all()
        )
        fixture = lab16.quarter_fixture()
        pd.testing.assert_frame_equal(
            lab16.standalone_q3(fixture), lab16.standalone_q3(fixture.iloc[::-1])
        )
        with self.assertRaisesRegex(ValueError, "cumulative"):
            lab16.standalone_q3(
                fixture.assign(Basis=pd.Series(["YTD", pd.NA], dtype="string"))
            )
        for key, value, error in (
            ("Basis", "Standalone", "cumulative"),
            ("Fiscal start", "2025-01-01", "Fiscal start"),
            ("Currency", "KRW", "Currency"),
            ("Scope", "Separate", "Scope"),
            ("Through", "2026-12-31", "nine-month"),
        ):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, error):
                wrong = fixture.copy()
                wrong.loc[1, key] = value
                lab16.standalone_q3(wrong)

    def test_eps_revision_breadth_does_not_determine_consensus_direction(self):
        rows = load(next(EXAMPLES.glob("32_*.py"))).magnitude_case()
        self.assertEqual(rows["Up revisions"].tolist(), [3, 3])
        self.assertEqual(rows["Down revisions"].tolist(), [1, 1])
        self.assertEqual(rows["Net breadth %"].tolist(), [50, 50])
        self.assertEqual(rows["Before EPS USD"].tolist(), [2, 2])
        self.assertEqual(rows["After EPS USD"].tolist(), [1.965, 2.07])
        self.assertEqual(rows["Consensus change %"].tolist(), [-1.75, 3.5])

    def test_fx_bridge_reconciles_usd_loss_despite_local_gain(self):
        marks, bridge = load(next(EXAMPLES.glob("12_*.py"))).return_case()
        self.assertEqual(marks["Value USD"].tolist(), [50, 49])
        self.assertAlmostEqual(bridge["Local price contribution pp"], 5)
        self.assertAlmostEqual(bridge["Currency contribution pp"], -20 / 3)
        self.assertAlmostEqual(bridge["Interaction contribution pp"], -1 / 3)
        self.assertAlmostEqual(bridge["Additive approximation %"], -5 / 3)
        self.assertAlmostEqual(bridge["USD price return %"], -2)
        self.assertAlmostEqual(
            bridge.filter(like="contribution").sum(), bridge["USD price return %"]
        )

    def test_dividend_cash_page_can_omit_highest_observable_yield(self):
        rows = load(next(EXAMPLES.glob("21_*.py"))).ranking_case().set_index("Symbol")
        self.assertEqual(rows.loc[rows["In mock page"]].index.tolist(), list("ABCDE"))
        self.assertEqual(rows["Cash filter"].eq("Pass").sum(), 6)
        ordered = rows["Yield order"].dropna().sort_values()
        self.assertEqual(ordered.index.tolist(), ["F", "D", "E", "A", "C"])
        self.assertAlmostEqual(rows.at["F", "Trailing yield %"], 6)
        self.assertEqual(rows.at["B", "Cash filter"], "Pass")
        self.assertEqual(rows.at["G", "Cash filter"], "Unknown")
        self.assertTrue(
            rows.loc[["B", "G"], ["Trailing yield %", "Yield order"]]
            .isna()
            .to_numpy()
            .all()
        )

    def test_session_schedule_requires_ordered_aware_endpoints_on_the_named_local_date(
        self,
    ):
        f = practice_frame(9)
        f.loc[0, "start"] = "2025-02-03T14:30:00Z"
        rows = explore(8, f.iloc[::-1])
        self.assertEqual(rows["Regular hours"].tolist(), [6.5, 3.5])
        self.assertEqual(rows.start.iloc[0], "2025-02-03T09:30:00-05:00")
        for wrong in (
            "2025-02-03T16:00:00",
            "2025-02-03T09:29:00-05:00",
            "2025-02-04T16:00:00-05:00",
        ):
            with (
                self.subTest(end=wrong),
                self.assertRaisesRegex(ValueError, "offset|session|end"),
            ):
                explore(8, f.iloc[:1].assign(end=wrong))
        self.assertTrue(
            pd.isna(explore(8, f.iloc[:1].assign(end=None))["Regular hours"].iloc[0])
        )

    def test_live_session_evaluation_keeps_a_missing_provider_close_blank(self):
        from unittest.mock import patch

        path = next(EXAMPLES.glob("09_*.py"))
        example = load(path)
        zone = "America/New_York"
        periods = pd.DataFrame(
            {
                "start": [
                    pd.Timestamp("2026-11-25 09:30", tz=zone),
                    pd.Timestamp("2026-11-27 09:30", tz=zone),
                ],
                "end": [pd.Timestamp("2026-11-25 16:00", tz=zone), pd.NaT],
            },
            index=pd.DatetimeIndex(["2026-11-25", "2026-11-27"], tz=zone),
        )
        with (
            patch.object(example.yf, "Ticker") as ticker,
            patch.object(example.yf, "set_tz_cache_location"),
        ):
            ticker.return_value.get_history_metadata.return_value = {
                "exchangeTimezoneName": zone,
                "tradingPeriods": periods,
            }
            rows, _, mode = example.lab.evaluate(
                path, example.fetch, example.explore, live=True
            )
        ticker.assert_called_once_with("SPY")
        self.assertEqual(mode, "Live Yahoo request")
        self.assertEqual(rows.Date.tolist(), ["2026-11-25", "2026-11-27"])
        self.assertEqual(rows.iloc[0]["Regular hours"], 6.5)
        self.assertEqual(rows.iloc[0]["Seoul close"], "2026-11-26T06:00:00+09:00")
        self.assertEqual(rows.iloc[1]["Seoul open"], "2026-11-27T23:30:00+09:00")
        self.assertTrue(
            rows.iloc[1][["end", "Seoul close", "Regular hours"]].isna().all()
        )

    def test_seoul_clock_rolls_forward_without_relabeling_the_new_york_session(self):
        dates = ["2025-02-03", "2025-07-07"]
        frame = pd.DataFrame(
            {
                "Date": dates,
                "Zone": "America/New_York",
                "start": ["2025-02-03T14:30:00Z", "2025-07-07T13:30:00Z"],
                "end": ["2025-02-03T21:00:00Z", "2025-07-07T20:00:00Z"],
            }
        )
        rows = explore(8, frame.iloc[::-1])
        self.assertEqual(rows.Date.tolist(), dates)
        self.assertEqual(rows["Regular hours"].tolist(), [6.5, 6.5])
        self.assertEqual(
            rows["Seoul open"].tolist(),
            [
                "2025-02-03T23:30:00+09:00",
                "2025-07-07T22:30:00+09:00",
            ],
        )
        self.assertEqual(
            rows["Seoul close"].tolist(),
            [
                "2025-02-04T06:00:00+09:00",
                "2025-07-08T05:00:00+09:00",
            ],
        )
        self.assertTrue(
            pd.isna(explore(8, frame.assign(end=None))["Seoul close"]).all()
        )

    def test_missing_fiscal_year_is_not_one_year_growth(self):
        f = pd.DataFrame(
            {
                "Fiscal end": ["2022-06-30", "2024-06-30", "2025-06-30"],
                "TotalRevenue": [100, 120, 180],
            }
        )
        growth = explore(13, f)["YoY %"]
        self.assertTrue(growth.iloc[:2].isna().all())
        self.assertAlmostEqual(growth.iloc[-1], 50)

    def test_zero_activity_is_not_balanced_revision_breadth(self):
        f = pd.DataFrame({"upLast30days": [0, 1, 3], "downLast30days": [0, 1, 1]})
        breadth = explore(21, f)["Net breadth %"]
        self.assertTrue(pd.isna(breadth.iloc[0]))
        self.assertEqual(breadth.iloc[1:].tolist(), [0, 50])

    def test_analyst_denominators_use_only_known_counts_in_named_buckets(self):
        ratings = practice_frame(34).iloc[:1].assign(research_id=99)
        clean = explore(23, ratings).iloc[0]
        self.assertEqual((clean["Coverage"], clean["Buy share %"]), (10, 60))
        for bad in (-1, 0.5, None, True):
            with self.subTest(count=bad):
                row = explore(23, ratings.assign(sell=bad)).iloc[0]
                self.assertTrue(
                    pd.isna(row["Coverage"]) and pd.isna(row["Buy share %"])
                )
                self.assertTrue(
                    pd.isna(
                        explore(21, practice_frame(32).assign(downLast30days=bad))[
                            "Net breadth %"
                        ]
                    ).all()
                )
        self.assertTrue(
            pd.isna(explore(23, ratings.drop(columns="sell"))["Coverage"]).all()
        )

    def test_partial_holdings_overlap_does_not_renormalize(self):
        f = pd.DataFrame(
            {
                "Symbol": ["A", "B", "C"],
                "SPY": [0.10, 0.03, None],
                "QQQ": [0.04, 0.06, 0.12],
            }
        )
        self.assertAlmostEqual(explore(30, f)["Cumulative overlap %"].iloc[-1], 7.0)

    def test_partial_overlap_bounds_account_for_known_mismatches_and_residual_weight(
        self,
    ):
        from examples.practice_data import practice_frame

        frame = practice_frame(40)
        result = explore(30, frame.iloc[::-1])
        self.assertAlmostEqual(result["Documented overlap %"].iloc[0], 30)
        self.assertAlmostEqual(result["Conditional max overlap %"].iloc[0], 80)
        self.assertAlmostEqual(result["SPY disclosed %"].iloc[0], 85)
        self.assertAlmostEqual(result["QQQ disclosed %"].iloc[0], 65)
        full = pd.DataFrame(
            {"Symbol": ["A", "B"], "SPY": [0.4, 0.6], "QQQ": [0.7, 0.3]}
        )
        full_row = explore(30, full).iloc[0]
        self.assertAlmostEqual(full_row["Documented overlap %"], 70)
        self.assertAlmostEqual(full_row["Conditional max overlap %"], 70)

    def test_no_shared_rows_reports_partial_and_exact_zero_overlap_differently(self):
        partial = pd.DataFrame(
            {"Symbol": ["X", "Z"], "SPY": [0.6, None], "QQQ": [None, 0.7]}
        )
        for frame, spy, qqq, upper in (
            (partial, 60, 70, 70),
            (partial.assign(SPY=[1, None], QQQ=[None, 1]), 100, 100, 0),
        ):
            out = explore(30, frame)
            self.assertEqual(len(out), 1)
            row = out.iloc[0]
            self.assertEqual(row["Row type"], "Summary: no jointly disclosed holdings")
            self.assertTrue(
                row[["Symbol", "Shared weight %", "Cumulative overlap %"]].isna().all()
            )
            self.assertAlmostEqual(row["SPY disclosed %"], spy)
            self.assertAlmostEqual(row["QQQ disclosed %"], qqq)
            self.assertEqual(row["Documented overlap %"], 0)
            self.assertAlmostEqual(row["Conditional max overlap %"], upper)
        with self.assertRaisesRegex(ValueError, "each fund needs at least one valid"):
            explore(30, partial.assign(SPY=None))

    def test_partial_overlap_rejects_ambiguous_weights(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(40)
        with self.assertRaisesRegex(ValueError, "unique symbol"):
            explore(30, pd.concat([frame, frame.iloc[[0]]], ignore_index=True))
        with self.assertRaisesRegex(ValueError, "whole fund"):
            explore(30, frame.assign(SPY=[0.9, 0.3, None, None]))
        with self.assertRaisesRegex(ValueError, "fractions"):
            explore(30, frame.assign(QQQ=["unknown", "0.15", None, "0.3"]))

    def test_fund_overlap_rejects_false_evidence_of_shared_holdings(self):
        import numpy as np

        for symbol in ("", " ", " X ", 123, None):
            with (
                self.subTest(symbol=symbol),
                self.assertRaisesRegex(ValueError, "unique symbol"),
            ):
                explore(
                    30, pd.DataFrame({"Symbol": [symbol], "SPY": [0.8], "QQQ": [0.6]})
                )
        for weight in (True, np.bool_(False)):
            with (
                self.subTest(weight=weight),
                self.assertRaisesRegex(ValueError, "fractions"),
            ):
                explore(
                    30,
                    pd.DataFrame({"Symbol": ["X"], "SPY": [weight], "QQQ": [weight]}),
                )
        rows = explore(
            30, pd.DataFrame({"Symbol": ["X"], "SPY": ["0.0"], "QQQ": [0.6]})
        )
        self.assertEqual(rows.iloc[0]["Row type"], "Shared holding")
        self.assertEqual(rows.iloc[0]["Documented overlap %"], 0)

    def test_intraday_average_restarts_at_session_boundary(self):
        price = [10, 14, 9]
        f = pd.DataFrame(
            {
                "Bar start": [
                    "2025-04-07T09:30:00-04:00",
                    "2025-04-07T09:45:00-04:00",
                    "2025-04-08T09:30:00-04:00",
                ],
                "High": price,
                "Low": price,
                "Close": price,
                "Volume": [3, 1, 2],
            }
        )
        self.assertEqual(explore(34, f)["VWAP proxy"].tolist(), [10, 11, 9])

    def test_vwap_uses_ordered_instants_and_only_observed_volume(self):
        f = pd.DataFrame(
            {
                "Bar start": [
                    "2025-04-07T13:30:00Z",
                    "2025-04-07T09:45:00-04:00",
                    "2025-04-07T14:00:00Z",
                    "2025-04-08T09:30:00-04:00",
                ],
                "High": [10.0, None, 14.0, 9.0],
                "Low": [10.0, None, 14.0, 9.0],
                "Close": [10.0, None, 14.0, 9.0],
                "Volume": [3.0, 0.0, 1.0, 2.0],
            }
        )
        out = explore(34, f.iloc[::-1])
        self.assertEqual(out["VWAP proxy"].tolist(), [10.0, 11.0, 9.0])
        self.assertEqual(out["Bar start"].iloc[0], "2025-04-07T09:30:00-04:00")
        for invalid in (
            None,
            -1.0,
            float("inf"),
            1.0,
        ):  # unknown/bad volume, or an unpriced positive trade
            change = f.copy()
            change.loc[1, "Volume"] = invalid
            with self.subTest(volume=invalid):
                path = explore(34, change)["VWAP proxy"]
                self.assertTrue(pd.isna(path.iloc[1]))
                self.assertEqual(path.iloc[-1], 9.0)
        for invalid in ("2025-04-07T09:30:00-04:00", "2025-04-07T09:45:00"):
            change = f.copy()
            change.loc[1, "Bar start"] = invalid
            with self.subTest(clock=invalid), self.assertRaises(ValueError):
                explore(34, change)

    def test_vwap_cannot_bridge_a_missing_opening_or_interior_interval(self):
        f = pd.DataFrame(
            {
                "Bar start": [
                    "2025-04-07T09:30:00-04:00",
                    "2025-04-07T10:00:00-04:00",
                    "2025-04-08T09:45:00-04:00",
                    "2025-04-09T09:30:00-04:00",
                ],
                "High": 10.0,
                "Low": 10.0,
                "Close": 10.0,
                "Volume": 2.0,
            }
        )
        out = explore(34, f)
        self.assertEqual(out["Missing intervals"].tolist(), [0, 1, 1, 0])
        self.assertEqual(out["VWAP proxy"].isna().tolist(), [False, True, True, False])
        with self.assertRaisesRegex(ValueError, "15-minute"):
            explore(34, f.iloc[:1].assign(**{"Bar start": "2025-04-07T09:31:00-04:00"}))

    def test_bar_audit_keeps_bad_dates_that_would_be_rejected_by_the_return_labs(self):
        f = pd.DataFrame(
            {
                "Date": ["2024-02-29", "2025-02-29", None, "2025-3-3"],
                "Open": 10.0,
                "High": 11.0,
                "Low": 9.0,
                "Close": 10.0,
                "Volume": 100,
            }
        )
        rows = explore(47, f)
        self.assertEqual(rows.Date.tolist(), f.Date.tolist())
        self.assertEqual(rows.Audit.tolist(), ["OK"] + ["invalid date"] * 3)

    def test_beta_requires_nonconstant_benchmark(self):
        f = pd.DataFrame(
            {
                "Date": pd.bdate_range("2025-01-06", periods=4).strftime("%Y-%m-%d"),
                "SPY": [10] * 4,
                "QQQ": [10, 11, 12, 10],
            }
        )
        row = explore(41, f).iloc[0]
        self.assertEqual(row["Paired returns"], 3)
        self.assertTrue(pd.isna(row["QQQ beta vs SPY"]))

    def test_iv_gap_compares_only_matching_contracts(self):
        first, second = "2025-01-17", "2025-01-24"
        f = pd.DataFrame(
            {
                "Expiry": [first, first, second],
                "strike": [100, "100.00", 100],
                "Side": ["call", "put", "put"],
                "impliedVolatility": [0.20, 0.24, 0.29],
            }
        )
        gap = explore(45, f).set_index("Expiry")["Put minus call pp"]
        self.assertAlmostEqual(gap[first], 4)
        self.assertTrue(pd.isna(gap[second]))
        repeat = f.iloc[[0]].assign(strike="100.0", impliedVolatility=0.25)
        with self.assertRaisesRegex(ValueError, "duplicate contract key"):
            explore(45, pd.concat([f, repeat], ignore_index=True))
        with self.assertRaisesRegex(ValueError, "invalid expiry"):
            explore(45, f.assign(Expiry="2025-02-29"))

    def test_capstone_suppresses_only_metrics_that_depend_on_failed_coverage(self):
        f = pd.DataFrame(
            {
                "Date": pd.date_range("2025-01-01", periods=21).strftime("%Y-%m-%d"),
                "SPY": [float(v) for v in range(100, 121)],
                "QQQ": range(100, 142, 2),
                "IWM": [80.0] * 21,
            }
        )
        f.loc[10, "IWM"] = None  # interior missing close; TLT is absent entirely
        rows = explore(50, f).set_index("Ticker")
        self.assertAlmostEqual(rows.loc["QQQ", "Excess vs SPY pp"], 20.0)
        self.assertEqual(rows.loc["IWM", "Usable closes"], 20)
        self.assertEqual(rows.loc["TLT", "Usable closes"], 0)
        self.assertTrue(rows.loc[["IWM", "TLT"], "20-interval return %"].isna().all())
        f.loc[5, "SPY"] = float("inf")
        rows = explore(50, f).set_index("Ticker")
        self.assertTrue(
            rows[["Excess vs SPY pp", "Annualized tracking error %"]].isna().all().all()
        )
        self.assertEqual(rows.loc["QQQ", "Status"], "complete")
        self.assertAlmostEqual(rows.loc["QQQ", "20-interval return %"], 40.0)

    def test_tracking_error_can_be_positive_with_zero_endpoint_excess(self):
        dates = pd.date_range("2025-01-01", periods=21).strftime("%Y-%m-%d")
        closes = [100.0] * 21
        varied = closes.copy()
        varied[10] = 110
        f = pd.DataFrame({"Date": dates, "SPY": closes, "QQQ": varied, "IWM": closes})
        rows = explore(50, f).set_index("Ticker")
        self.assertEqual(rows.at["QQQ", "Excess vs SPY pp"], 0)
        expected = (
            pd.Series(varied).pct_change(fill_method=None).std(ddof=1) * 252**0.5 * 100
        )
        self.assertAlmostEqual(rows.at["QQQ", "Annualized tracking error %"], expected)
        self.assertEqual(rows.at["IWM", "Annualized tracking error %"], 0)
        self.assertTrue(pd.isna(rows.at["TLT", "Annualized tracking error %"]))

    def test_scorecard_does_not_count_status_flags_as_closes(self):
        dates = pd.bdate_range("2025-01-02", periods=21).strftime("%Y-%m-%d")
        tape = pd.DataFrame({"Date": dates, "SPY": 100.0, "QQQ": 100.0, "IWM": 100.0})
        metric = "Annualized tracking error %"
        for symbol in ("QQQ", "SPY"):
            frame = tape.astype({symbol: object})
            frame.loc[10, symbol] = True
            rows = explore(50, frame).set_index("Ticker")
            with self.subTest(symbol=symbol):
                self.assertEqual(rows.at[symbol, "Usable closes"], 20)
                self.assertEqual(rows.at[symbol, "Status"], "insufficient coverage")
                self.assertTrue(
                    rows.loc[
                        symbol,
                        [
                            "20-interval return %",
                            "Annualized vol %",
                            "Excess vs SPY pp",
                            metric,
                        ],
                    ]
                    .isna()
                    .all()
                )
                self.assertEqual(rows.at["IWM", "20-interval return %"], 0)
                if symbol == "SPY":
                    self.assertTrue(
                        rows[["Excess vs SPY pp", metric]].isna().all().all()
                    )
                else:
                    self.assertEqual(rows.at["IWM", metric], 0)
        numeric = tape.copy()
        numeric.loc[10, "QQQ"] = 1.0
        row = explore(50, numeric).set_index("Ticker").loc["QQQ"]
        self.assertEqual(row["Usable closes"], 21)
        self.assertEqual(row["20-interval return %"], 0)
        self.assertAlmostEqual(row[metric], 35161.76068835666)

    def test_scorecard_detects_duplicate_on_window_boundary(self):
        dates = pd.bdate_range("2025-01-02", periods=21).strftime("%Y-%m-%d").tolist()
        duplicated = pd.DataFrame({"Date": [dates[0], *dates], "SPY": 100.0})
        with self.assertRaisesRegex(ValueError, "unique"):
            explore(50, duplicated)

    def test_near_zero_iv_is_visible_but_not_a_comparable_estimate(self):
        f = pd.DataFrame(
            {
                "Expiry": "2025-01-17",
                "Side": ["call", "put"] * 3,
                "strike": [100, 100, 101, 101, 102, 102],
                "Spot": 100,
                "Days": 7,
                "Target": 7,
                "bid": 1.0,
                "ask": 2.0,
                "impliedVolatility": [1e-5, 0.20, 0.25, 1e-6, 0.00002, 0.02],
            }
        )
        pairs = explore(45, f)
        self.assertAlmostEqual(pairs["Call IV %"].iloc[0], 0.001)
        self.assertTrue(pairs["Put minus call pp"].iloc[:2].isna().all())
        self.assertAlmostEqual(pairs["Put minus call pp"].iloc[2], 1.998)
        calls = f.loc[f.Side == "call"].copy()
        rows = explore(11, calls).set_index("strike")
        self.assertTrue(pd.isna(rows.loc[100, "Screened IV %"]))
        self.assertEqual(rows.loc[101, "Screened IV %"], 25)

        # The term lesson outputs one call per maturity, not a cross-strike slice.
        calls.loc[calls["strike"].eq(101), ["Expiry", "Days", "Target"]] = [
            "2025-02-07",
            28,
            30,
        ]
        term = explore(46, calls).set_index("strike")
        self.assertEqual(term.index.tolist(), [100, 101])
        self.assertTrue(pd.isna(term.loc[100, "Screened IV %"]))
        self.assertEqual(term.loc[101, "Screened IV %"], 25)
