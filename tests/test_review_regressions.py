"""Small counterexamples found while reviewing the complete course; no network."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
import quant_input as q
import trade_replay as tr
from lab_ids import new_id
from test_course import EXAMPLES, load, original_example


def lesson(number):
    return load(original_example(number))


def prices():
    moves = np.array([[0.02, 0.005], [-0.01, 0.01], [0.03, -0.005], [-0.02, 0.0]])
    path = 100 * np.vstack([np.ones(2), (1 + moves).cumprod(axis=0)])
    return pd.DataFrame(
        {
            "Date": pd.bdate_range("2024-01-02", periods=len(path)).strftime(
                "%Y-%m-%d"
            ),
            "SPY": path[:, 0],
            "TLT": path[:, 1],
        }
    )


class ReviewRegressions(unittest.TestCase):
    def test_live_eps_basis_requires_matching_reported_currency(self):
        run = lesson(9)
        for currency, expected, status in (
            ("USD", 1.0, "Same reported currency"),
            ("EUR", np.nan, "Reported currencies differ"),
            (None, np.nan, "Currency unavailable"),
        ):
            with (
                self.subTest(currency=currency),
                patch.object(run.yf, "Ticker") as ticker,
            ):
                gaap = pd.DataFrame({"avg": [1.0], "currency": ["USD"]}, index=["0q"])
                normalized = pd.DataFrame({"avg": [2.0]}, index=["0q"])
                if currency is not None:
                    normalized["currency"] = currency
                ticker.return_value.get_earnings_estimate.side_effect = [
                    gaap,
                    normalized,
                ]
                report, _, _ = run.lab.evaluate(
                    run.__file__, run.fetch, run.explore, live=True
                )
                self.assertEqual(
                    report[["gaap", "normalized"]].iloc[0].tolist(), [1, 2]
                )
                self.assertEqual(report["Currency check"].item(), status)
                np.testing.assert_allclose(report["Normalized minus GAAP"], [expected])

    def test_first_bars_distinguishes_a_zero_range_from_invalid_prices(self):
        prices = pd.DataFrame(
            {
                "High": [101, 100, 99, float("inf"), None, "bad", 100],
                "Low": [99, 100, 101, 99, 99, 99, 0],
            }
        )
        rows = lesson(1).explore(prices)
        pd.testing.assert_frame_equal(rows.drop(columns="Range USD"), prices)
        np.testing.assert_allclose(rows["Range USD"], [2, 0] + [np.nan] * 5)

    def test_common_base_can_reverse_rank_on_the_same_end_date(self):
        case = lesson(36).anchor_case()
        self.assertEqual(case["Start date"].tolist(), ["2025-02-03", "2025-02-04"])
        self.assertEqual(case["End date"].tolist(), ["2025-02-05"] * 2)
        np.testing.assert_allclose(case["Fund A return %"], [20, -4])
        np.testing.assert_allclose(case["Fund B return %"], [10, 10])
        self.assertEqual(case["Leader"].tolist(), ["Fund A", "Fund B"])

    def test_tracking_error_does_not_measure_compounded_underperformance(self):
        rows = lesson(50).tracking_case()
        self.assertEqual(rows["Usable closes"].tolist(), [21, 21, 21])
        self.assertAlmostEqual(rows.at["Fund A", "Annualized tracking error %"], 0)
        self.assertAlmostEqual(
            rows.at["Fund A", "Ending difference vs benchmark pp"],
            100 * (1.001**20 - 1.002**20),
        )
        self.assertAlmostEqual(
            rows.at["Fund B", "Ending difference vs benchmark pp"], 0
        )
        b_sd = (1.012 - 1.002**2 / 1.012) / 2 * np.sqrt(20 / 19)
        self.assertAlmostEqual(
            rows.at["Fund B", "Annualized tracking error %"], 100 * np.sqrt(252) * b_sd
        )

    def test_realized_volatility_on_matched_dates_depends_on_closing_mark(self):
        rows = lesson(37).mark_case()
        self.assertEqual(rows["Last trade"].tolist(), [99, 101] * 5 + [99])
        self.assertTrue(rows["Midpoint"].eq(100).all())
        columns = ["Last trade 10-day vol %", "Midpoint 10-day vol %"]
        self.assertTrue(rows[columns].iloc[:-1].isna().all().all())
        expected = (101 / 99 - 99 / 101) / 2 * np.sqrt(252 * 10 / 9) * 100
        np.testing.assert_allclose(rows[columns].iloc[-1].astype(float), [expected, 0])

    def test_batch_returns_do_not_bridge_a_missing_price_before_pairing(self):
        rows = lesson(3).alignment_case()
        self.assertTrue(pd.isna(rows.at["2025-02-04", "B close"]))
        self.assertEqual(rows.at["2025-02-05", "B close"], 121)
        np.testing.assert_allclose(rows["A session %"], [np.nan, 5, 0, 10])
        np.testing.assert_allclose(rows["B session %"], [np.nan, np.nan, np.nan, 10])
        np.testing.assert_allclose(rows["A drop-first %"], [np.nan, np.nan, 5, 10])
        np.testing.assert_allclose(rows["B drop-first %"], [np.nan, np.nan, 21, 10])
        self.assertEqual(rows.at["2025-02-05", "Drop-first prior date"], "2025-02-03")
        self.assertEqual(rows.at["2025-02-06", "Drop-first prior date"], "2025-02-05")

    def test_split_cash_entitlement_uses_new_shares_on_either_price_basis(self):
        rows = lesson(33).cash_basis_case().set_index("Basis or diagnostic")
        np.testing.assert_allclose(rows["Previous value USD"], [100, 100, 100, 100])
        np.testing.assert_allclose(rows["Ending share value USD"], [98, 98, 98, 98])
        self.assertEqual(rows["Shares counted for dividend"].tolist(), [2, 2, 1, 0])
        np.testing.assert_allclose(rows["Cash entitlement counted USD"], [4, 4, 2, 0])
        np.testing.assert_allclose(
            rows["Ending value counted USD"], [102, 102, 100, 98]
        )
        np.testing.assert_allclose(rows["Return %"], [2, 2, 0, -2])

    def test_korean_prices_and_position_quantities_need_unambiguous_listing_keys(self):
        module = lesson(31)
        date = "2025-02-12"
        frame = pd.DataFrame(
            {"Date": [date], "005930.KS": [100_000], "005935.KS": [100_000]}
        )
        watchlist = module.explore(frame)
        self.assertEqual(watchlist["Yahoo symbol"].tolist(), ["005930.KS", "005935.KS"])
        holdings = pd.Series({"005930.KS": 2, "005935.KS": 1})
        _, totals = module.closing_snapshot(frame, holdings, date)
        self.assertEqual(totals["Same-session portfolio value KRW"], 300_000)
        repeated = pd.Series([2, 2], index=["005930.KS", "005930.KS"])
        with self.assertRaisesRegex(ValueError, "one position quantity"):
            module.closing_snapshot(frame, repeated, date)
        for bad, error in (
            (pd.concat([frame, frame]), "unique observed session dates"),
            (frame.assign(Date="2025-02-30"), "unique observed session dates"),
            (
                pd.concat([frame, frame[["005930.KS"]]], axis=1),
                "one column per Yahoo symbol",
            ),
        ):
            with self.subTest(error=error):
                with self.assertRaisesRegex(ValueError, error):
                    module.explore(bad)
                with self.assertRaisesRegex(ValueError, error):
                    module.closing_snapshot(bad, holdings, date)

    def test_korean_close_report_separates_current_total_from_last_mark_reference(self):
        marks, totals = lesson(31).mark_case()
        self.assertEqual(marks.index.tolist(), ["005930.KS", "069500.KS"])
        self.assertEqual(
            marks["Last valid session"].tolist(), ["2025-02-12", "2025-02-11"]
        )
        self.assertEqual(totals["Listings with same-session marks"], 1)
        self.assertEqual(totals["Known same-session subtotal KRW"], 200_000)
        self.assertTrue(pd.isna(totals["Same-session portfolio value KRW"]))
        self.assertEqual(totals["Mixed-date last-mark reference KRW"], 320_000)

    def test_korean_close_report_never_borrows_a_mark_from_the_future(self):
        frame = pd.DataFrame(
            {"Date": ["2025-02-13", "2025-02-12"], "000001.KS": [42_000, 0]}
        )
        holdings = pd.Series({"000001.KS": 3})
        module = lesson(31)
        marks, totals = module.closing_snapshot(frame, holdings, "2025-02-12")
        self.assertTrue(pd.isna(marks.at["000001.KS", "Last valid session"]))
        self.assertEqual(totals["Listings with same-session marks"], 0)
        self.assertTrue(pd.isna(totals["Mixed-date last-mark reference KRW"]))
        _, later = module.closing_snapshot(frame, holdings, "2025-02-13")
        self.assertEqual(later["Same-session portfolio value KRW"], 126_000)

    def test_cross_market_coverage_requires_usable_prices_not_nonempty_cells(self):
        frame = pd.DataFrame(
            {
                "Date": [f"2025-02-{day:02d}" for day in (3, 4, 5, 6, 7)],
                "SPY": [100, 101, 0, np.inf, None],
                "069500.KS": [40_000, "bad quote", 41_000, -1, None],
            }
        )
        rows = lesson(48).explore(frame)
        self.assertEqual(
            rows["Coverage"].tolist(),
            ["paired date", "US only", "Korea only", "neither", "neither"],
        )
        pd.testing.assert_frame_equal(rows.drop(columns="Coverage"), frame)

    def test_korean_mark_coverage_ignores_zero_units_but_rejects_unknown_size(self):
        run = lesson(31).closing_snapshot
        day = "2025-02-12"
        frame = pd.DataFrame(
            {"Date": [day], "005930.KS": [100_000], "069500.KS": [np.nan]}
        )
        positions = pd.Series({"005930.KS": 2, "069500.KS": 0})
        marks, totals = run(frame, positions, day)
        self.assertTrue(
            pd.isna(marks.at["069500.KS", "Close on requested session KRW"])
        )
        self.assertEqual(marks.at["069500.KS", "Same-session value KRW"], 0)
        self.assertEqual(totals["Listings held"], 1)
        self.assertEqual(totals["Listings with same-session marks"], 1)
        self.assertEqual(totals["Same-session portfolio value KRW"], 200_000)
        self.assertEqual(totals["Mixed-date last-mark reference KRW"], 200_000)
        _, flat = run(frame, positions * 0, day)
        self.assertTrue(flat.eq(0).all())
        _, unpriced = run(frame, pd.Series({"005930.KS": 0, "069500.KS": -1}), day)
        self.assertTrue(pd.isna(unpriced["Same-session portfolio value KRW"]))
        self.assertTrue(pd.isna(unpriced["Known same-session subtotal KRW"]))
        for bad in (pd.NA, np.inf, True):
            with (
                self.subTest(bad=bad),
                self.assertRaisesRegex(ValueError, "finite position quantity"),
            ):
                run(frame, pd.Series({"005930.KS": 2, "069500.KS": bad}), day)

    def test_cross_market_coverage_requires_one_real_label_per_date(self):
        run = lesson(48)
        frame = pd.DataFrame(
            {
                "Date": ["2025-02-04", "2025-02-03"],
                "SPY": [101, 100],
                "069500.KS": [None, 40_000],
            }
        )
        ordered = run.explore(frame)
        self.assertEqual(ordered["Date"].tolist(), ["2025-02-03", "2025-02-04"])
        self.assertEqual(ordered["Coverage"].tolist(), ["paired date", "US only"])
        for first in (
            "2025-02-03",
            "2025-02-30",
            "2025-2-4",
            "2025-02-04T00:00Z",
            None,
        ):
            with self.subTest(first=first):
                invalid = frame.assign(Date=[first, "2025-02-03"])
                with self.assertRaisesRegex(
                    ValueError, "unique observed session dates"
                ):
                    run.explore(invalid)

    def test_cross_market_revisions_preserve_the_original_information_set(self):
        module = lesson(48)
        tape, decisions = module.revision_fixture()
        labels = ["2025-02-03T20:59Z", *decisions, "2025-02-05T07:00Z"]
        rows = module.replay_versions(tape.iloc[::-1], labels)
        self.assertTrue(pd.isna(rows["As-of price"].iloc[0]))
        self.assertEqual(rows["As-of price"].iloc[1:].tolist(), [101, 112, 110, 110])
        self.assertEqual(
            rows["Last arrival price"].iloc[1:].tolist(), [101, 99, 110, 110]
        )
        self.assertEqual(
            rows["Version usable at"].iloc[2], pd.Timestamp("2025-02-04T21:02Z")
        )
        for malformed, reason in (
            (pd.concat([tape, tape.iloc[:1]]), "one version"),
            (tape.assign(**{"US usable at": "2025-02-03T20:00Z"}), "before it occurs"),
            (
                tape.assign(**{"US close at": "2025-02-03 21:00"}),
                "explicit time offsets",
            ),
            (tape.assign(**{"US price": pd.NA}), "positive finite"),
        ):
            with (
                self.subTest(reason=reason),
                self.assertRaisesRegex(ValueError, reason),
            ):
                module.replay_versions(malformed, decisions)

    def test_cross_market_revision_audit_does_not_read_future_prices(self):
        module = lesson(48)
        tape, decisions = module.revision_fixture()
        bad = tape.copy()
        bad.loc[3, "US price"] = -1
        early = [decisions[1], "2025-02-03T20:59Z", decisions[0]]
        original = module.replay_versions(tape, early)
        pd.testing.assert_frame_equal(
            module.replay_versions(bad, early), original, check_exact=True
        )
        self.assertEqual(original["As-of price"].iloc[0], 112)
        with self.assertRaisesRegex(ValueError, "positive finite"):
            module.replay_versions(bad, ["2025-02-05T07:00Z", *early])
        before_all = module.replay_versions(bad, ["2025-02-03T20:59Z"])
        self.assertTrue(before_all["As-of price"].isna().all())

    def test_volatility_clustering_does_not_display_degenerate_lag_correlations(self):
        module = lesson(62)
        dates = pd.date_range("2025-01-01", periods=5).strftime("%Y-%m-%d")
        short = module.explore(pd.DataFrame({"Date": dates[:4], "A": [1, 2, 3, 2]}))
        self.assertTrue(short[["Signed lag 1", "Magnitude lag 1"]].isna().all().all())
        alternating = module.explore(
            pd.DataFrame({"Date": dates, "A": [1, 1.5, 0.75, 1.125, 0.5625]})
        )
        self.assertAlmostEqual(alternating["Signed lag 1"].item(), -1)
        self.assertTrue(pd.isna(alternating["Magnitude lag 1"].item()))
        self.assertTrue(pd.isna(module.lag_one(pd.Series([1, 1, 1, 2]))))
        self.assertTrue(pd.isna(module.lag_one(pd.Series([2, 1, 1, 1]))))
        case = module.shock_case()
        self.assertEqual(case["Pairs"].tolist(), [11, 11])
        self.assertGreater(case["Magnitude lag 1"].iloc[1], 0)
        self.assertLess(case["Squared lag 1"].iloc[1], 0)

    def test_volume_baseline_uses_only_prior_comparable_regular_rows(self):
        from examples.practice_data import practice_frame

        run = lesson(49).explore
        sample = practice_frame(16)
        rows = run(sample.iloc[::-1]).set_index("Date")
        self.assertAlmostEqual(rows.at["2025-03-12", "Prior median"], 100)
        self.assertAlmostEqual(rows.at["2025-03-12", "Volume multiple"], 2)
        self.assertAlmostEqual(rows.at["2025-03-13", "Prior median"], 110)
        for day in ("2025-03-10", "2025-03-11"):
            self.assertTrue(pd.isna(rows.at[day, "Volume multiple"]))
            self.assertTrue(pd.isna(rows.at[day, "Prior median"]))
        changed = sample.copy()
        changed.loc[changed.Date.eq("2025-03-12"), "Volume"] = 2000
        updated = run(changed).set_index("Date")
        self.assertEqual(updated.at["2025-03-12", "Prior median"], 100)
        self.assertEqual(updated.at["2025-03-12", "Volume multiple"], 20)
        untyped = run(sample.drop(columns="Session type")).set_index("Date")
        self.assertEqual(untyped.at["2025-03-12", "Prior median"], 90)
        self.assertIn("unverified", untyped.at["2025-03-12", "Comparison basis"])
        missing = sample.copy()
        missing.loc[missing.Date.eq("2025-03-03"), "Volume"] = None
        withheld = run(missing).set_index("Date")
        self.assertTrue(pd.isna(withheld.at["2025-03-12", "Volume multiple"]))
        self.assertEqual(withheld.at["2025-03-13", "Prior median"], 110)
        with self.assertRaisesRegex(ValueError, "session type"):
            run(sample.assign(**{"Session type": "unknown"}))

    def test_daily_volume_baseline_withholds_invalid_share_counts_until_window_recovers(
        self,
    ):
        dates = pd.bdate_range("2025-03-03", periods=12).strftime("%Y-%m-%d")
        volumes = [80, 90, 95, 120, 130, 100.5, 200, 110, 120, 130, 140, 0]
        frame = pd.DataFrame({"Date": dates, "Volume": volumes})
        run = lesson(49).explore
        for tape in (frame, frame.assign(**{"Session type": "regular"})):
            with self.subTest(labeled="Session type" in tape):
                bad_day = run(tape.iloc[:6]).iloc[-1]
                self.assertEqual(bad_day["Volume"], 100.5)
                self.assertEqual(bad_day["Prior median"], 95)
                self.assertTrue(pd.isna(bad_day["Volume multiple"]))
                rows = run(tape).set_index("Date")
                self.assertTrue(rows["Prior median"].iloc[:5].isna().all())
                self.assertTrue(rows["Volume multiple"].iloc[:5].isna().all())
                self.assertEqual(rows.iloc[-1]["Prior median"], 130)
                self.assertEqual(rows.iloc[-1]["Volume multiple"], 0)
                corrected = tape.copy()
                corrected.loc[5, "Volume"] = 100
                valid_day = run(corrected.iloc[:7]).iloc[-1]
                self.assertEqual(valid_day["Prior median"], 100)
                self.assertEqual(valid_day["Volume multiple"], 2)

    def test_intraday_volume_pace_uses_a_matched_historical_horizon(self):
        history, rows = lesson(49).pace_case()
        self.assertEqual(len(history), 5)
        self.assertTrue(history["Prior session"].lt("2025-03-10").all())
        self.assertTrue(
            history["First 30 minutes shares"]
            .lt(history["Completed session shares"])
            .all()
        )
        self.assertEqual(rows["Current first 30 minutes shares"].tolist(), [750, 750])
        np.testing.assert_allclose(rows["Prior median shares"], [600, 1_000])
        np.testing.assert_allclose(rows["Multiple"], [1.25, 0.75])

    def test_volume_split_case_requires_documented_share_basis(self):
        rows = lesson(49).split_volume_case()
        self.assertEqual(rows["Displayed prior median"].tolist(), [100, 100])
        self.assertEqual(rows["Current new shares"].tolist(), [200, 200])
        self.assertEqual(rows["Prior median in new shares"].tolist(), [200, 100])
        self.assertEqual(rows["Comparable multiple"].tolist(), [1.0, 2.0])
        self.assertEqual(rows["Wrong-basis multiple"].tolist(), [2.0, 1.0])

    def test_session_measurements_do_not_depend_on_file_order_or_count_a_date_twice(
        self,
    ):
        from examples.practice_data import practice_frame

        for number in (2, 3, 12, 32, 33, 35, 36, 37, 38, 39, 40, 41, 42, 49, 104, 105):
            explore = lesson(number).explore
            frame = practice_frame(new_id(number)).reset_index(drop=True)
            with self.subTest(lab=number, case="newest first"):
                ordered = explore(frame.copy()).reset_index(drop=True)
                reversed_rows = explore(
                    frame.iloc[::-1].reset_index(drop=True)
                ).reset_index(drop=True)
                pd.testing.assert_frame_equal(reversed_rows, ordered)
            with (
                self.subTest(lab=number, case="repeated oldest session"),
                self.assertRaisesRegex(ValueError, "unique"),
            ):
                explore(pd.concat([frame.iloc[:1], frame], ignore_index=True))

    def test_bar_price_moves_do_not_jump_across_bad_or_duplicate_dates(self):
        frame = pd.DataFrame(
            {
                "Date": [
                    "2025-01-06",
                    "2025-01-07",
                    "2025-01-08",
                    "2025-01-09",
                    "2025-01-10",
                    "2025-01-10",
                    "2025-01-13",
                    "2025-01-14",
                ],
                "Open": [100, 100, 110, 121, 133, 133, 146, 146],
                "High": [102, 99, 111, 122, 134, 134, 147, 161],
                "Low": [99, 98, 109, 120, 132, 132, 145, 145],
                "Close": [100, 101, 110, 121, 133, 133, 146, 160],
                "Volume": [100, 100, 100, -1, 100, 100, 100, 100],
            }
        )
        rows = lesson(47).explore(frame.iloc[::-1]).iloc[::-1].reset_index(drop=True)
        self.assertIn("invalid OHLC", rows.at[1, "Audit"])
        self.assertEqual(rows.at[2, "Price move status"], "Previous price bar withheld")
        self.assertEqual(rows.at[3, "Audit"], "negative volume")
        self.assertAlmostEqual(rows.at[3, "Observed close move %"], 10)
        self.assertTrue(
            rows["Observed close move %"].iloc[[0, 1, 2, 4, 5, 6]].isna().all()
        )
        self.assertAlmostEqual(
            rows.at[7, "Observed close move %"], 100 * (160 / 146 - 1)
        )
        self.assertNotIn("Audit", frame)

    def test_stock_bar_audit_flags_fractional_share_volume_without_erasing_returns(
        self,
    ):
        prices = [100.0, 101.0, 102.0, 103.0]
        frame = pd.DataFrame(
            {
                "Date": ["2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09"],
                "Open": prices,
                "High": prices,
                "Low": prices,
                "Close": prices,
                "Volume": [100, 100.5, 0, float("inf")],
            }
        )
        rows = lesson(47).explore(frame)
        self.assertEqual(
            rows["Audit"].tolist(),
            ["OK", "fractional share volume", "OK", "missing/nonfinite"],
        )
        pd.testing.assert_series_equal(rows["Volume"], frame["Volume"])
        self.assertEqual(rows.at[1, "Price move status"], "Eligible")
        np.testing.assert_allclose(
            rows["Observed close move %"].iloc[1:],
            100 * (np.array(prices[1:]) / prices[:-1] - 1),
        )

    def test_revenue_growth_rejects_leap_day_clamping_and_handles_zero_base(self):
        frame = pd.DataFrame(
            {
                "Fiscal end": [
                    "2024-02-29",
                    "2023-02-28",
                    "2025-06-30",
                    "2024-06-30",
                    "2026-06-30",
                ],
                "TotalRevenue": [120e9, 100e9, 10e9, 0, 0],
            }
        )
        result = lesson(13).explore(frame).set_index("Fiscal end")
        self.assertTrue(pd.isna(result.at["2024-02-29", "Prior fiscal end"]))
        self.assertTrue(pd.isna(result.at["2024-02-29", "YoY %"]))
        self.assertEqual(result.at["2025-06-30", "Prior fiscal end"], "2024-06-30")
        self.assertEqual(result.at["2025-06-30", "YoY sales change USD bn"], 10)
        self.assertTrue(pd.isna(result.at["2025-06-30", "YoY %"]))
        self.assertEqual(result.at["2026-06-30", "YoY %"], -100)
        with self.assertRaisesRegex(ValueError, "unique"):
            lesson(13).explore(pd.concat([frame, frame.iloc[:1]], ignore_index=True))

    def test_cash_conversion_separates_low_profits_from_losses_and_unmatched_periods(
        self,
    ):
        frame = pd.DataFrame(
            {
                "Fiscal end": [
                    "2024-06-30",
                    "2023-06-30",
                    "2022-06-30",
                    "2021-06-30",
                    "2020-06-30",
                ],
                "NetIncome": [1e7, -1e7, 0, np.inf, 1e9],
                "OperatingCashFlow": [1e9, 1e9, 1e9, 1e9, np.nan],
            }
        )
        rows = lesson(18).explore(frame).set_index("Fiscal end")
        self.assertAlmostEqual(rows.at["2024-06-30", "Cash / earnings"], 100)
        self.assertAlmostEqual(
            rows.at["2024-06-30", "Cash minus earnings USD bn"], 0.99
        )
        self.assertAlmostEqual(
            rows.at["2023-06-30", "Cash minus earnings USD bn"], 1.01
        )
        self.assertTrue(rows["Cash / earnings"].iloc[:-1].isna().all())
        self.assertEqual(
            rows["Ratio status"].tolist(),
            [
                "Operating cash unavailable",
                "Earnings unavailable",
                "Nonpositive earnings",
                "Nonpositive earnings",
                "Comparable",
            ],
        )

    def test_share_increment_and_fixed_earnings_reduction_use_different_denominators(
        self,
    ):
        frame = pd.DataFrame(
            {
                "Fiscal end": [
                    "2021-06-30",
                    "2022-06-30",
                    "2023-06-30",
                    "2024-06-30",
                    "2025-06-30",
                ],
                "BasicAverageShares": [100e6, 100e6, 100e6, 0, 100e6],
                "DilutedAverageShares": [125e6, 100e6, 99e6, 100e6, np.inf],
            }
        )
        rows = lesson(17).explore(frame.iloc[::-1])
        self.assertEqual(rows["Extra shares mn"].iloc[:2].tolist(), [25, 0])
        self.assertEqual(rows["Increment %"].iloc[:2].tolist(), [25, 0])
        self.assertEqual(
            rows["Fixed-earnings EPS reduction %"].iloc[:2].tolist(), [20, 0]
        )
        self.assertEqual(rows.at[2, "Count status"], "Review diluted below basic")
        self.assertTrue(rows["Fixed-earnings EPS reduction %"].iloc[2:].isna().all())

    def test_fcf_sign_review_is_independent_of_the_residual(self):
        frame = pd.DataFrame(
            {
                "Fiscal end": ["2024-06-30", "2021-06-30", "2022-06-30", "2023-06-30"],
                "OperatingCashFlow": [np.nan, 12e9, 12e9, -2e9],
                "CapitalExpenditure": [-5e9, -5e9, 5e9, -5e9],
                "FreeCashFlow": [7e9, 7e9 + 1, 17e9, -7e9],
            }
        )
        rows = lesson(16).explore(frame)
        self.assertEqual(
            rows["Capex sign status"].tolist(),
            [
                "Outflow or zero",
                "Review positive capex",
                "Outflow or zero",
                "Outflow or zero",
            ],
        )
        self.assertEqual(
            rows["Residual status"].tolist(),
            ["Matches within USD 1"] * 3 + ["Unavailable: missing input"],
        )
        self.assertAlmostEqual(rows.at[0, "Capex burden %"], 100 * 5 / 12)
        self.assertTrue(rows["Capex burden %"].iloc[1:].isna().all())
        self.assertEqual(rows.at[1, "Rebuilt FCF USD bn"], 17)
        changed = lesson(16).explore(
            frame.assign(FreeCashFlow=frame["FreeCashFlow"] + 2)
        )
        self.assertEqual(changed.at[0, "Residual status"], "Difference to review")

    def test_industry_leader_uses_coverage_before_truncating_display(self):
        run = lesson(29)
        weights = [0.16, 0.12, 0.10, 0.08, 0.06, 0.04, 0.03, 0.02, 0.0]
        frame = pd.DataFrame({"Symbol": list("ABCDEFGHI"), "market weight": weights})
        known = run.explore(frame)
        self.assertEqual(known["Symbol"].tolist(), list("ABCDEFGH"))
        self.assertEqual(known["Leader = 1"].iloc[0], 1)
        self.assertAlmostEqual(known["Leader = 1"].iloc[1], 0.75)
        for unknown in (float("nan"), float("inf"), -0.01, 2.0):
            frame.loc[8, "market weight"] = unknown
            rows = run.explore(frame)
            self.assertEqual(rows["Symbol"].tolist(), list("ABCDEFGH"))
            self.assertEqual(
                rows["Industry weight %"].tolist(), known["Industry weight %"].tolist()
            )
            self.assertTrue(rows["Leader = 1"].isna().all())
            self.assertTrue(rows["Unknown peer weights"].eq(1).all())
        zero_only = run.explore(frame.assign(**{"market weight": 0.0}))
        self.assertTrue(zero_only["Leader = 1"].isna().all())
        self.assertTrue(zero_only["Unknown peer weights"].eq(0).all())

    def test_industry_flags_do_not_count_as_weights_in_live_response(self):
        run = lesson(29)
        for flag in (True, False, np.bool_(True), np.bool_(False)):
            with self.subTest(flag=flag, type=type(flag)):
                peers = pd.DataFrame(
                    {
                        "name": ["Alpha", "Malformed", "Zero"],
                        "market weight": [0.16, flag, 0.0],
                    },
                    index=["AAA", "BAD", "ZERO"],
                )
                with patch.object(run.yf, "Industry") as industry:
                    industry.return_value.top_companies = peers
                    rows, _, _ = run.lab.evaluate(
                        run.__file__, run.fetch, run.explore, live=True
                    )
                    industry.assert_called_once_with("semiconductors", region="US")

                self.assertEqual(rows["Symbol"].tolist(), ["AAA", "ZERO", "BAD"])
                self.assertEqual(rows["Industry weight %"].iloc[:2].tolist(), [16, 0])
                self.assertTrue(pd.isna(rows["Industry weight %"].iloc[-1]))
                self.assertTrue(rows["Leader = 1"].isna().all())
                self.assertTrue(rows["Unknown peer weights"].eq(1).all())

    def test_unknown_holding_weight_prevents_asserting_a_ranked_total(self):
        run = lesson(26)
        missing = run.missing_case().set_index("Ticker")
        self.assertEqual(missing.loc["B", "Known cumulative %"], 13)
        self.assertTrue(pd.isna(missing.loc["C", "Fund weight %"]))
        self.assertTrue(missing["Cumulative %"].isna().all())
        frame = pd.DataFrame(
            {"Ticker": ["C", "A", "B"], "Holding Percent": [0, 0.08, 0.05]}
        )
        known = run.explore(frame)
        self.assertEqual(known["Ticker"].tolist(), ["A", "B", "C"])
        self.assertEqual(known["Cumulative %"].tolist(), [8, 13, 13])
        with self.assertRaisesRegex(ValueError, "unique nonblank"):
            run.explore(frame.assign(Ticker=["C", "A", " a "]))
        with self.assertRaisesRegex(ValueError, "fractions from zero to one"):
            run.explore(frame.assign(**{"Holding Percent": [0, 8, 0.05]}))

    def test_bar_audit_treats_nullable_and_numpy_missing_values_alike(self):
        run = lesson(47)
        frame = pd.DataFrame(
            {
                "Date": pd.date_range("2025-01-06", periods=5, freq="D").strftime(
                    "%Y-%m-%d"
                ),
                "Open": [100.0] * 5,
                "High": [110.0] * 5,
                "Low": [90.0] * 5,
                "Close": [100.0, None, 102.0, 103.0, 104.0],
                "Volume": [100.0, 100.0, 100.0, None, 100.0],
            }
        )
        nullable = frame.astype({name: "Float64" for name in frame.columns[1:]})
        expected = run.explore(frame)
        actual = run.explore(nullable)
        for name in ("Audit", "Price move status"):
            self.assertListEqual(actual[name].tolist(), expected[name].tolist())
        self.assertEqual(actual.loc[1, "Audit"], "missing/nonfinite")
        self.assertEqual(
            actual.loc[1, "Price move status"], "Current price bar withheld"
        )
        self.assertEqual(
            actual.loc[2, "Price move status"], "Previous price bar withheld"
        )
        self.assertEqual(actual.loc[3, "Audit"], "missing/nonfinite")
        self.assertEqual(actual.loc[3, "Price move status"], "Eligible")
        self.assertAlmostEqual(
            actual.loc[3, "Observed close move %"], 100 * (103 / 102 - 1)
        )

    def test_working_capital_can_rise_while_current_ratio_falls(self):
        frame = pd.DataFrame(
            {
                "Fiscal end": ["2025-06-30", "2021-06-30", "2024-06-30", "2022-06-30"],
                "CurrentAssets": [170e9, 120e9, 180e9, 160e9],
                "CurrentLiabilities": [0, 100e9, 140e9, 135e9],
            }
        )
        rows = lesson(15).explore(frame).set_index("Fiscal end")
        row = rows.loc["2022-06-30"]
        self.assertEqual(row["Assets effect USD bn"], 40)
        self.assertEqual(row["Liabilities effect USD bn"], -35)
        self.assertEqual(row["Working capital change USD bn"], 5)
        self.assertLess(row["Current ratio change"], 0)
        self.assertTrue(pd.isna(rows.at["2024-06-30", "Working capital change USD bn"]))
        self.assertEqual(rows.at["2025-06-30", "Working capital change USD bn"], 130)
        self.assertTrue(pd.isna(rows.at["2025-06-30", "Current ratio change"]))
        frame.loc[frame["Fiscal end"].eq("2021-06-30"), "CurrentAssets"] = -1
        self.assertTrue(
            pd.isna(
                lesson(15)
                .explore(frame)
                .set_index("Fiscal end")
                .at["2022-06-30", "Working capital change USD bn"]
            )
        )

    def test_split_audit_keeps_unknown_actions_and_quantifies_double_adjustment(self):
        frame = pd.DataFrame(
            {
                "Date": pd.date_range("2025-01-06", periods=7).strftime("%Y-%m-%d"),
                "Close": [50, 50, 50, 50, 50, np.nan, 50],
                "Stock Splits": [0, 2, 0.5, -1, np.inf, np.nan, 2],
            }
        )
        rows = lesson(33).explore(frame)
        wrong = rows["Double-adjusted move % (wrong)"]
        self.assertFalse(rows.at[0, "Split recorded"])
        self.assertTrue(rows.at[1, "Split recorded"])
        self.assertEqual(rows.at[1, "Price move %"], 0)
        self.assertEqual(wrong.at[1], 100)
        self.assertEqual(wrong.at[2], -50)
        self.assertTrue(rows["Split recorded"].iloc[3:6].isna().all())
        self.assertTrue(wrong.drop(index=[1, 2]).isna().all())

    def test_same_date_fx_can_be_unavailable_at_the_seoul_reporting_cutoff(self):
        run = lesson(32)
        case = run.cutoff_case()
        self.assertEqual(case["Indicative USD"].tolist(), [50, 56])
        self.assertEqual(
            case["Quote time"].dt.strftime("%H:%M").tolist(), ["15:20", "23:00"]
        )
        quotes = pd.DataFrame(
            {
                "Quote time": ["2025-02-12T15:29+09:00", "2025-02-12T15:20+09:00"],
                "Received at": ["2025-02-12T15:31+09:00", "2025-02-12T15:32+09:00"],
                "KRW per USD": [1500, 1400],
            }
        )
        missing = run.cutoff_mark(70_000, quotes, "2025-02-12T06:30Z")
        self.assertTrue(pd.isna(missing["Indicative USD"]))
        later = run.cutoff_mark(70_000, quotes, "2025-02-12T06:32Z")
        self.assertEqual(later["KRW per USD"], 1500)  # latest quote, not latest receipt
        self.assertAlmostEqual(later["Indicative USD"], 70_000 / 1500)
        with self.assertRaisesRegex(ValueError, "receipt no earlier"):
            run.cutoff_mark(
                70_000,
                quotes.assign(**{"Received at": "2025-02-12T06:00Z"}),
                "2025-02-12T06:30Z",
            )

    def test_dividend_currency_revaluation_does_not_change_the_won_entitlement(self):
        run = lesson(32)
        rows = run.dividend_fx_case()
        self.assertEqual(rows["Dividend KRW"].tolist(), [1400, 1400, 1400])
        self.assertEqual(rows["Ex-date value USD"].tolist(), [1, 1, 1])
        np.testing.assert_allclose(rows["Payment value USD"].iloc[:2], [1.12, 0.875])
        np.testing.assert_allclose(rows["FX revaluation USD"].iloc[:2], [0.12, -0.125])
        self.assertTrue(
            rows[["Payment value USD", "FX revaluation USD"]].iloc[-1].isna().all()
        )
        invalid = run.translated_usd(pd.Series([1400, 1400]), pd.Series([0, np.inf]))
        self.assertTrue(invalid.isna().all())

    def test_realized_volatility_does_not_compress_a_missing_scheduled_close(self):
        rows = lesson(37).gap_case().set_index("Date")
        ten, twenty = "10-day vol %", "20-day vol %"
        wrong = "Compressed 10-day vol % (wrong)"
        self.assertTrue(rows[ten].iloc[:2].isna().all())
        self.assertTrue(rows[twenty].iloc[:-1].isna().all())
        self.assertAlmostEqual(rows[wrong].iloc[0], 10 * np.sqrt(252 / 10))
        self.assertEqual(rows[ten].first_valid_index(), "2025-02-04")
        self.assertEqual(rows[twenty].first_valid_index(), "2025-02-18")
        self.assertEqual(rows.at["2025-02-18", twenty], 0)

    def test_drawdown_flag_withholds_mark_without_erasing_peak(self):
        mod = load(next(EXAMPLES.glob("47_*.py")))
        bars = pd.DataFrame(
            {
                "Date": ["2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09"],
                "Adj Close": [100, 95, True, 98],
            }
        )
        out = mod.drawdown_table(bars)
        self.assertTrue(pd.isna(out.at[2, "Drawdown %"]))
        self.assertEqual(out["Running peak"].tolist(), [100] * 4)
        self.assertAlmostEqual(out.at[3, "Drawdown %"], -2)
        bars.at[2, "Adj Close"] = 1
        self.assertAlmostEqual(mod.drawdown_table(bars).at[2, "Drawdown %"], -99)

    def test_drawdown_carries_only_a_known_past_peak_and_preserves_missing_marks(self):
        run = lesson(38)
        result = run.peak_case()
        self.assertEqual(result["Window peak"].tolist(), [100, 100, 100, 125])
        self.assertEqual(result["With prior peak"].tolist(), [120, 120, 120, 125])
        np.testing.assert_allclose(result["Window drawdown %"], [0, -10, -5, 0])
        np.testing.assert_allclose(
            result["Drawdown with prior peak %"],
            100 * (np.array([100, 90, 95, 125]) / [120, 120, 120, 125] - 1),
        )
        bars = result[["Date", "Close"]].rename(columns={"Close": "Adj Close"})
        bars.loc[0, "Adj Close"] = 0
        calculated = run.drawdown_table(bars.iloc[::-1], opening_peak=120)
        self.assertTrue(pd.isna(calculated.loc[0, "Drawdown %"]))
        self.assertAlmostEqual(calculated.loc[1, "Drawdown %"], -25)
        with self.assertRaisesRegex(ValueError, "finite positive"):
            run.drawdown_table(bars, opening_peak=np.inf)

    def test_drawdown_keeps_the_known_peak_without_inventing_a_missing_close(self):
        run = lesson(38)
        bars = pd.DataFrame(
            {
                "Date": [
                    "2025-01-06",
                    "2025-01-07",
                    "2025-01-08",
                    "2025-01-09",
                    "2025-01-10",
                ],
                "Adj Close": pd.Series([pd.NA, 100, pd.NA, 90, 125], dtype="Int64"),
            }
        )
        current = run.drawdown_table(bars.iloc[::-1])
        np.testing.assert_allclose(
            current["Running peak"], [np.nan, 100, 100, 100, 125]
        )
        np.testing.assert_allclose(current["Drawdown %"], [np.nan, 0, np.nan, -10, 0])
        carried = run.drawdown_table(bars, opening_peak=120.5)
        np.testing.assert_allclose(carried["Running peak"], [120.5] * 4 + [125])
        self.assertTrue(carried["Drawdown %"].iloc[[0, 2]].isna().all())
        self.assertAlmostEqual(carried.loc[3, "Drawdown %"], 100 * (90 / 120.5 - 1))
        self.assertEqual(
            run.explore(bars)["Date"].tolist(),
            ["2025-01-09", "2025-01-07", "2025-01-10"],
        )

    def test_expected_schedule_withholds_only_the_unidentified_overnight_gap(self):
        run = lesson(42)
        rows = run.schedule_case()
        self.assertEqual(rows["Calendar days"].tolist(), [2, 2])
        self.assertEqual(rows["Skipped scheduled sessions"].tolist(), [0, 1])
        np.testing.assert_allclose(rows["Close to open %"], [5, 5])
        np.testing.assert_allclose(rows["Session %"], [5, 5])
        np.testing.assert_allclose(rows["Compounded %"], [10.25, 10.25])
        np.testing.assert_allclose(rows["Compounded %"], rows["Close move %"])
        self.assertAlmostEqual(rows["Overnight on consecutive sessions %"].iloc[0], 5)
        self.assertTrue(pd.isna(rows["Overnight on consecutive sessions %"].iloc[1]))
        bars = pd.DataFrame(
            {
                "Date": ["2025-01-07", "2025-01-09"],
                "Open": [100, 105],
                "Close": [100, 110.25],
            }
        )
        with self.assertRaisesRegex(ValueError, "outside the supplied"):
            run.explore(bars, expected_sessions=["2025-01-07"])

    def test_sell_stop_limit_uses_post_trigger_bids_and_includes_the_floor(self):
        run = lesson(42)
        events = (
            ("09:29:59", "bid", 9_700, 100),  # Not triggered by this bid.
            ("09:30:00", "last", 9_800, 0),  # Trigger equality.
            ("09:30:01", "bid", 9_699, 300),  # Below the limit.
            ("09:30:02", "bid", 9_700, 40),  # Partial fill at the limit.
            ("09:30:03", "bid", 9_720, 20),
        )
        params = dict(shares=100, cost=10_000, stop=9_800, limit=9_700, close=9_400)
        self.assertEqual(
            run.replay_stop(events[:1], **params), (None, [], 100, 0, -60_000)
        )
        self.assertEqual(
            run.replay_stop(events, **params),
            (
                ("09:30:00", 9_800),
                [("09:30:02", 9_700, 40), ("09:30:03", 9_720, 20)],
                40,
                -17_600,
                -24_000,
            ),
        )

    def test_intraday_vwap_uses_receipt_not_interval_start(self):
        rows = lesson(34).availability_case().set_index("Decision time ET")
        self.assertEqual(rows["Completed bars received"].tolist(), [0, 1, 1, 2])
        np.testing.assert_allclose(
            rows["Available VWAP proxy"], [np.nan, 100, 100, 107.50]
        )
        np.testing.assert_allclose(rows["Bar-start proxy (look-ahead)"], [107.50] * 4)

    def test_intraday_vwap_needs_declared_close_and_the_full_prefix(self):
        run = lesson(34)
        evidence = run.closing_case().set_index("Declared close ET")
        self.assertEqual(evidence["Last observed proxy"].tolist(), [100, 100])
        self.assertEqual(evidence.at["13:00", "Closing bar proxy"], 100)
        self.assertTrue(pd.isna(evidence.at["16:00", "Closing bar proxy"]))

        starts = pd.date_range("2025-01-06T09:30:00-05:00", periods=15, freq="15min")
        frame = pd.DataFrame(
            {"Bar start": starts, "High": 101, "Low": 99, "Close": 100, "Volume": 100}
        )
        early_close = "2025-01-06T13:00:00-05:00"
        self.assertTrue(
            pd.isna(run.closing_proxy(frame.iloc[:14].drop(5), early_close))
        )
        self.assertEqual(
            run.closing_proxy(frame.iloc[:14].iloc[::-1], early_close), 100
        )
        with self.assertRaisesRegex(ValueError, "outside the declared session"):
            run.closing_proxy(frame, early_close)
        with self.assertRaisesRegex(ValueError, "outside the declared session"):
            run.closing_proxy(frame.iloc[:14], "2025-01-07T13:00:00-05:00")
        with self.assertRaisesRegex(ValueError, "15-minute session grid"):
            run.closing_proxy(frame.iloc[:14], "2025-01-06T12:58:00-05:00")

    def test_intraday_vwap_distinguishes_invalid_share_volume_from_reported_zero(self):
        starts = [
            "2025-01-06T09:30-05:00",
            "2025-01-06T09:45-05:00",
            "2025-01-06T10:00-05:00",
            "2025-01-07T09:30-05:00",
        ]
        tape = pd.DataFrame(
            {
                "Bar start": starts,
                "High": [10, 40, 20, 30],
                "Low": [10, 40, 20, 30],
                "Close": [10, 40, 20, 30],
                "Volume": [100, 100.5, 300, 50],
            }
        )
        run = lesson(34).explore
        rows = run(tape)
        self.assertEqual(rows["Missing intervals"].tolist(), [0, 0, 0])
        np.testing.assert_allclose(rows["VWAP proxy"], [10, np.nan, 30])
        zero = tape.copy()
        zero.loc[1, ["High", "Low", "Close"]] = np.nan
        zero.loc[1, "Volume"] = 0
        np.testing.assert_allclose(run(zero)["VWAP proxy"], [10, 17.5, 30])

    def test_matching_intraday_bars_do_not_identify_trade_vwap_or_fill_quality(self):
        rows = lesson(34).trade_case()
        bar = ["Open", "High", "Low", "Close", "Volume"]
        self.assertEqual(rows[bar].values.tolist(), [[100, 102, 98, 100, 100]] * 2)
        self.assertEqual(rows["Bar VWAP proxy"].tolist(), [100, 100])
        np.testing.assert_allclose(rows["Trade VWAP"], [101.92, 98.08])
        np.testing.assert_allclose(rows["$100 fill minus trade VWAP"], [-1.92, 1.92])

    def test_true_range_does_not_use_a_close_outside_its_own_bounds(self):
        frame = pd.DataFrame(
            {
                "Date": [f"2025-01-{n:02d}" for n in range(6, 13)],
                "High": pd.Series([101, 101, 101, pd.NA, 101, 101, 101], dtype="Int64"),
                "Low": pd.Series([99, 99, 99, 99, 99, pd.NA, 99], dtype="Int64"),
                "Close": pd.Series([100, 120, 99, 100, 100, 120, 100], dtype="Int64"),
            }
        )
        rows = lesson(39).range_table(frame.iloc[::-1])
        self.assertEqual(rows.loc[1, "Close"], 120)
        self.assertEqual(rows.loc[1, "True range"], 2)
        self.assertTrue(pd.isna(rows.loc[2, "Prior close used"]))
        self.assertTrue(pd.isna(rows.loc[2, "True range"]))
        self.assertTrue(pd.isna(rows.loc[3, "True range"]))
        self.assertEqual(rows.loc[4, "True range"], 2)
        self.assertTrue(pd.isna(rows.loc[6, "True range"]))

    def test_true_range_does_not_bridge_a_missing_scheduled_close(self):
        run = lesson(39).range_table
        dates = pd.bdate_range("2025-02-03", periods=20).strftime("%Y-%m-%d").delete(5)
        full = pd.DataFrame({"Date": dates, "High": 102, "Low": 100, "Close": 101})
        full.loc[0, ["High", "Low", "Close"]] = [101, 99, 100]
        gap = full.drop(index=1)
        observed = run(gap).set_index("Date")
        self.assertEqual(observed.at[dates[2], "True range"], 2)
        audited = run(gap, expected_sessions=dates).set_index("Date")
        self.assertEqual(audited.index.tolist(), dates.tolist())
        self.assertTrue(pd.isna(audited.at[dates[1], "Close"]))
        self.assertEqual(audited.at[dates[2], "Day range"], 2)
        self.assertTrue(pd.isna(audited.at[dates[2], "True range"]))
        self.assertEqual(audited.at[dates[3], "True range"], 2)
        self.assertTrue(pd.isna(audited.at[dates[15], "14-bar mean"]))
        self.assertEqual(audited.at[dates[16], "14-bar mean"], 2)
        pd.testing.assert_frame_equal(
            run(full), run(full, expected_sessions=dates), check_exact=True
        )
        with self.assertRaisesRegex(ValueError, "outside"):
            run(full, expected_sessions=dates[:-1])

    def test_wilder_retains_shock_after_simple_window_expires_and_reseeds(self):
        run = lesson(39)
        result = run.atr_case().set_index("Stage")
        self.assertEqual(result["True range"].tolist(), [2, 16, 2, 2])
        self.assertEqual(result["14-bar mean"].tolist(), [2, 3, 3, 2])
        np.testing.assert_allclose(
            result["Wilder 14-bar"], [2, 3, 2 + (13 / 14) ** 13, 2 + (13 / 14) ** 14]
        )
        ranges = pd.Series([2] * 14 + [16, None] + [4] * 14, dtype=float)
        smooth = run.wilder_14(ranges)
        self.assertEqual(smooth.iloc[13:15].tolist(), [2, 3])
        self.assertTrue(smooth.iloc[15:29].isna().all())
        self.assertEqual(smooth.iloc[29], 4)

    def test_dividend_receivable_bridges_ex_date_and_payment_quarters(self):
        rows = lesson(35).timing_case().set_index("Quarter")
        self.assertEqual(rows.index.tolist(), ["2025Q1", "2025Q2", "2025Q3"])
        self.assertEqual(
            rows.values.tolist(), [[0, 60, 0, 60], [60, 40, 80, 20], [20, 0, 20, 0]]
        )
        residual = (
            rows["Opening receivable cents"]
            + rows["Ex-date accrual cents"]
            - rows["Cash received cents"]
            - rows["Closing receivable cents"]
        )
        self.assertTrue(residual.eq(0).all())

    def test_equal_pair_counts_can_still_imply_impossible_portfolio_variance(self):
        tape, pairs, audit = lesson(40).incoherent_case()
        self.assertEqual(
            list(zip(pairs["Asset"], pairs["Peer"])),
            [("A", "B"), ("A", "C"), ("B", "C")],
        )
        self.assertEqual(pairs["Paired returns"].tolist(), [4, 4, 4])
        np.testing.assert_allclose(pairs["Correlation"], [1, 1, -1])
        self.assertEqual(audit["Common return rows"], 0)
        self.assertEqual(len(tape), 12)
        self.assertAlmostEqual(audit["Smallest eigenvalue"], -1)
        self.assertAlmostEqual(audit["Implied variance (unit variance inputs)"], -3)

    def test_reversed_beta_is_not_reciprocal_and_constant_predictor_is_undefined(self):
        rows = lesson(41).direction_case().set_index("Case")
        self.assertEqual(rows["Pairs"].tolist(), [4, 4, 4])
        np.testing.assert_allclose(rows["Asset on benchmark"].iloc[:2], [2, 2])
        np.testing.assert_allclose(rows["Benchmark on asset"], [0.5, 0.25, 0])
        np.testing.assert_allclose(rows["Slope product"].iloc[:2], [1, 0.5])
        np.testing.assert_allclose(
            rows["Slope product"], rows["Correlation squared"], equal_nan=True
        )
        self.assertTrue(pd.isna(rows.at["Constant benchmark", "Asset on benchmark"]))
        self.assertTrue(pd.isna(rows.at["Constant benchmark", "Correlation squared"]))

    def test_identical_split_and_close_pair_do_not_identify_holder_return(self):
        rows = lesson(33).share_basis_case()
        same_pair = ["Previous close", "Event close", "Split ratio", "Price move %"]
        self.assertEqual(
            rows.iloc[0][same_pair].tolist(), rows.iloc[2][same_pair].tolist()
        )
        self.assertEqual(rows["Previous shares in quoted units"].tolist(), [1, 2, 2])
        self.assertEqual(rows["Event shares"].tolist(), [2, 2, 2])
        self.assertEqual(rows["Value before"].tolist(), [100, 100, 200])
        self.assertEqual(rows["Value after"].tolist(), [100, 100, 100])
        self.assertEqual(rows["Holder return %"].tolist(), [0, 0, -50])

    def test_a_bad_close_invalidates_both_adjacent_returns_but_not_the_peer(self):
        dates = ["2025-01-06", "2025-01-07", "2025-01-08", "2025-01-09"]
        for bad in (0, -1, np.inf, np.nan):
            f = pd.DataFrame(
                {
                    "Date": dates,
                    "SPY": [100.0, bad, 110.0, 121.0],
                    "QQQ": [10.0, 11.0, 12.0, 13.0],
                }
            )
            with self.subTest(value=bad):
                rows = lesson(3).explore(f)
                self.assertTrue(rows["SPY change %"].iloc[:3].isna().all())
                self.assertAlmostEqual(rows["SPY change %"].iloc[-1], 10.0)
                self.assertEqual(rows["QQQ change %"].count(), 3)
                watch = lesson(12).explore(f.iloc[:2]).set_index("Ticker")
                self.assertEqual(
                    (watch.at["SPY", "Last date"], watch.at["SPY", "Status"]),
                    (dates[0], "lagging"),
                )
                self.assertTrue(pd.isna(watch.at["SPY", "Latest change %"]))

    def test_opening_gap_names_both_observed_dates_without_assuming_no_session_was_omitted(
        self,
    ):
        # An absent Tuesday is not the same as a Tuesday bar with a missing close.
        dates = ["2025-01-06", "2025-01-08", "2025-01-09"]
        frame = pd.DataFrame(
            {
                "Date": dates,
                "Open": [100.0, 110.0, np.nan],
                "Close": [100.0, 112.0, 112.0],
            }
        )
        result = lesson(42).explore(frame).set_index("Date")
        wednesday = result.loc[dates[1]]
        self.assertEqual(
            (wednesday["From close date"], wednesday["Calendar days"]), (dates[0], 2)
        )
        self.assertAlmostEqual(wednesday["Close to open %"], 10.0)
        self.assertAlmostEqual(wednesday["Compounded %"], wednesday["Close move %"])
        self.assertNotIn(
            "Overnight %", result
        )  # the missing Tuesday could hide another full session
        thursday = result.loc[dates[2]]
        self.assertTrue(pd.isna(thursday["Compounded %"]))
        self.assertEqual(thursday["Close move %"], 0.0)

    def test_sector_weights_reject_invalid_values_without_changing_the_listing(self):
        raw = [
            0.06,
            "0.07",
            0,
            1,
            "6%",
            True,
            np.bool_(False),
            -0.1,
            1.2,
            np.inf,
            pd.NA,
        ]
        symbols = [f"S{i}" for i in range(len(raw))]
        frame = pd.DataFrame({"Symbol": symbols, "name": None, "market weight": raw})
        rows = lesson(6).explore(frame)
        self.assertEqual(rows.Symbol.tolist(), symbols)
        self.assertTrue(rows.name.isna().all())
        np.testing.assert_allclose(rows["Market weight %"].iloc[:4], [6, 7, 0, 100])
        self.assertTrue(rows["Market weight %"].iloc[4:].isna().all())
        self.assertTrue(
            lesson(6)
            .explore(frame.drop(columns="market weight"))["Market weight %"]
            .isna()
            .all()
        )

    def test_asset_mix_preserves_zero_and_signed_values_without_scaling_invalid_inputs(
        self,
    ):
        from types import SimpleNamespace
        from unittest.mock import patch

        mod = lesson(25)
        weights = {
            "known": "0.06",
            "negative": -0.05,
            "zero": 0,
            "boolean": True,
            "percent_text": "6%",
            "infinite": np.inf,
            "unknown": None,
        }
        with patch.object(
            mod.yf,
            "Ticker",
            return_value=SimpleNamespace(
                funds_data=SimpleNamespace(asset_classes=weights)
            ),
        ):
            frame = mod.fetch()
        self.assertTrue(
            pd.api.types.is_bool(frame.set_index("Asset class").at["boolean", "Weight"])
        )
        rows = mod.explore(frame).set_index("Asset class")["Weight %"]
        self.assertEqual(rows.index[:3].tolist(), ["known", "zero", "negative"])
        np.testing.assert_allclose(rows.iloc[:3], [6, 0, -5])
        self.assertTrue(rows.iloc[3:].isna().all())

    def test_holdings_concentration_does_not_rank_boolean_weights(self):
        mod = lesson(26)
        for weight in (True, np.bool_(False)):
            frame = pd.DataFrame(
                {"Ticker": ["A", "B"], "Holding Percent": [0.08, weight]}
            )
            with (
                self.subTest(weight=weight),
                self.assertRaisesRegex(ValueError, "not booleans"),
            ):
                mod.explore(frame)
        rows = mod.explore(
            pd.DataFrame(
                {"Ticker": ["A", "B", "C"], "Holding Percent": [0.08, 0, None]}
            )
        )
        self.assertEqual(rows["Fund weight %"].iloc[:2].tolist(), [8, 0])
        self.assertTrue(rows["Cumulative %"].isna().all())

    def test_analyst_target_summary_requires_consistent_reported_bounds(self):
        run = lesson(24).explore
        frame = pd.DataFrame(
            {
                "Statistic": ["low", "median", "mean", "high"],
                "Target": [90, 110, 100, 120],
                "Current": 100,
            }
        )
        np.testing.assert_allclose(run(frame)["Distance %"], [-10, 10, 0, 20])
        incomplete = frame.copy()
        incomplete.loc[3, "Target"] = np.nan
        self.assertAlmostEqual(run(incomplete).at[1, "Distance %"], 10)
        self.assertTrue(pd.isna(run(incomplete).at[3, "Distance %"]))
        for data in (
            [90, 130, 100, 120],
            [90, 100, 80, 120],
            [130, None, None, 120],
            [90, 80, 100, None],
        ):
            with (
                self.subTest(data=data),
                self.assertRaisesRegex(ValueError, "target bounds"),
            ):
                run(frame.assign(Target=data))
        earlier = frame.assign(**{"Snapshot date": "2025-02-03"})
        later = frame.assign(
            Target=[90, 130, 100, 120], **{"Snapshot date": "2025-02-10"}
        )
        with self.assertRaisesRegex(ValueError, "target bounds"):
            run(pd.concat([earlier, later], ignore_index=True))

    def test_long_only_holdings_cannot_disclose_more_than_the_whole_fund(self):
        run = lesson(26).explore
        for third in (0, None):
            frame = pd.DataFrame(
                {"Ticker": ["A", "B", "C"], "Holding Percent": [0.60, 0.50, third]}
            )
            with (
                self.subTest(third=third),
                self.assertRaisesRegex(ValueError, "exceed the whole fund"),
            ):
                run(frame)
        full = pd.DataFrame(
            {"Ticker": ["A", "B", "C"], "Holding Percent": [0.60, 0.30, 0.10]}
        )
        np.testing.assert_allclose(run(full)["Cumulative %"], [60, 90, 100])

    def test_sector_tilt_preserves_the_known_weight_when_the_other_side_is_invalid(
        self,
    ):
        from types import SimpleNamespace
        from unittest.mock import patch

        mod = lesson(27)
        weights = {
            "SPY": {
                "Technology": 0.20,
                "False flag": True,
                "Text percent": "6%",
                "Bonds": 0,
            },
            "QQQ": {
                "Technology": "0.30",
                "False flag": 0.10,
                "Text percent": 0.11,
                "Bonds": 0.02,
                "QQQ only": 0.01,
                "Infinite": np.inf,
            },
        }
        with patch.object(
            mod.yf,
            "Ticker",
            side_effect=lambda symbol: SimpleNamespace(
                funds_data=SimpleNamespace(sector_weightings=weights[symbol])
            ),
        ):
            raw = mod.fetch()
        rows = mod.explore(raw).set_index("Sector")
        self.assertEqual(rows.index[:2].tolist(), ["Technology", "Bonds"])
        self.assertAlmostEqual(rows.at["Technology", "Tilt pp"], 10)
        self.assertEqual(rows.at["Bonds", "SPY %"], 0)
        self.assertEqual(rows.at["Bonds", "Tilt pp"], 2)
        for label, known in (("False flag", 10), ("Text percent", 11), ("QQQ only", 1)):
            self.assertEqual(rows.at[label, "QQQ %"], known)
            self.assertTrue(rows.loc[label, ["SPY %", "Tilt pp"]].isna().all())
        self.assertTrue(rows.loc["Infinite"].isna().all())
        self.assertTrue(mod.explore(raw.drop(columns="SPY"))["Tilt pp"].isna().all())

    def test_sector_tilt_rejects_out_of_range_allocations_but_not_valid_underweights(
        self,
    ):
        raw = pd.DataFrame(
            {
                "Sector": [
                    "Over 100%",
                    "Negative weight",
                    "Underweight",
                    "Full vs zero",
                ],
                "SPY": [0.20, -0.05, 0.20, 1],
                "QQQ": [1.20, 0.15, 0.10, 0],
            }
        ).astype({"SPY": "Float64", "QQQ": "Float64"})
        rows = lesson(27).explore(raw).set_index("Sector")
        self.assertEqual(rows.at["Over 100%", "SPY %"], 20)
        self.assertTrue(rows.loc["Over 100%", ["QQQ %", "Tilt pp"]].isna().all())
        self.assertEqual(rows.at["Negative weight", "QQQ %"], 15)
        self.assertTrue(rows.loc["Negative weight", ["SPY %", "Tilt pp"]].isna().all())
        self.assertEqual(rows.at["Underweight", "Tilt pp"], -10)
        self.assertEqual(rows.at["Full vs zero", "Tilt pp"], -100)

    def test_nearest_call_strikes_never_fill_with_missing_or_invalid_strikes(self):
        from types import SimpleNamespace
        from unittest.mock import patch

        mod = lesson(11)
        path = mod.__file__
        calls = pd.DataFrame(
            {
                "contractSymbol": ["A", "B", "No strike", "C"],
                "strike": [95, 100, np.nan, 105],
                "bid": [2, 2, 2, 1],
                "ask": [4, np.nan, 4, 2],
                "impliedVolatility": 0.2,
            }
        )
        stock = SimpleNamespace(options=["2030-01-18"])
        stock.option_chain = unittest.mock.Mock(
            return_value=SimpleNamespace(
                underlying={"regularMarketPrice": 100}, calls=calls
            )
        )
        with (
            patch.object(mod.yf, "Ticker", return_value=stock),
            patch.object(mod.yf, "set_tz_cache_location"),
        ):
            rows, _, _ = mod.lab.evaluate(path, mod.fetch, mod.explore, live=True)
            self.assertEqual(rows.strike.tolist(), [95.0, 100.0, 105.0])
            self.assertEqual(rows.contractSymbol.tolist(), ["A", "B", "C"])
            self.assertTrue(
                pd.isna(rows.set_index("contractSymbol").at["B", "Mid USD"])
            )
            stock.option_chain.return_value.calls = calls.assign(
                strike=[95, -5, np.inf, 0]
            )
            self.assertEqual(mod.fetch().strike.tolist(), [95.0])
            stock.option_chain.return_value.calls = calls.assign(
                strike=[True, np.nan, np.inf, 0]
            )
            with self.assertRaisesRegex(ValueError, "no valid call strikes"):
                mod.fetch()

    def test_weekly_bars_keep_incomplete_fields_unknown(self):
        frame = pd.DataFrame(
            {
                "Date": ["2025-01-06", "2025-01-07", "2025-01-08"],
                "Open": [10, 11, 12],
                "High": [11, np.nan, 13],
                "Low": [9, 10, 11],
                "Close": [10, 11, 12],
                "Volume": [100, np.nan, 300],
            }
        )
        week = lesson(4).explore(frame).iloc[0]
        self.assertEqual(week["Sessions"], 3)
        self.assertEqual(week["Open"], 10)
        self.assertEqual(week["Close"], 12)
        for column in ("High", "Volume"):
            with self.subTest(column=column):
                self.assertTrue(pd.isna(week[column]))

    def test_weekly_counts_invalid_rows_but_withholds_bad_prices_or_volume(self):
        run = lesson(4).explore
        dates = ["2025-01-06", "2025-01-07", "2025-01-08"]
        bars = pd.DataFrame(
            {
                "Date": dates,
                "Open": [100.0, 100.0, 101.0],
                "High": [102.0, 103.0, 102.0],
                "Low": [99.0, 98.0, 100.0],
                "Close": [101.0, 102.0, 101.0],
                "Volume": [100, 0, 200],
            }
        )
        prices = ["Open", "High", "Low", "Close"]
        bad_range = bars.assign(High=[102.0, 99.0, 102.0], Low=[99.0, 101.0, 100.0])
        week = run(bad_range, expected=dates).iloc[0]
        self.assertEqual(week["Session coverage"], "Complete dates")
        self.assertEqual(week["Sessions"], 3)
        self.assertTrue(week[prices].isna().all())
        self.assertEqual(week["Volume"], 300)
        out_of_range = bars.assign(Open=[100.0, 104.0, 101.0])
        self.assertTrue(run(out_of_range).iloc[0][prices].isna().all())
        for invalid in (-1, 0.5, float("inf"), None):
            with self.subTest(volume=invalid):
                week = run(bars.assign(Volume=[100, invalid, 200])).iloc[0]
                self.assertEqual(week[prices].tolist(), [100, 103, 98, 101])
                self.assertTrue(pd.isna(week["Volume"]))
        self.assertEqual(run(bars).iloc[0]["Volume"], 300)

    def test_weekly_intro_uses_first_last_extrema_and_total(self):
        frame = pd.DataFrame(
            {
                "Date": ["2025-01-08", "2025-01-06", "2025-01-07"],
                "Open": [103, 100, 105],
                "High": [106, 103, 110],
                "Low": [101, 99, 98],
                "Close": [104, 102, 103],
                "Volume": [150, 100, 200],
            }
        )
        self.assertEqual(
            lesson(4).explore(frame).iloc[0].to_dict(),
            {
                "Week ending": "2025-01-10",
                "Open": 100,
                "High": 110,
                "Low": 98,
                "Close": 104,
                "Volume": 450,
                "Sessions": 3,
            },
        )

    def test_weekly_optional_schedule_keeps_unobserved_bars_unknown(self):
        mod = lesson(4)
        bars, schedule = mod.coverage_fixture()
        audited = mod.audit_schedule(bars, schedule)
        pd.testing.assert_frame_equal(audited, mod.explore(bars, expected=schedule))
        self.assertEqual(audited["Sessions"].tolist(), [4, 4])
        self.assertEqual(audited["Expected sessions"].tolist(), [4, 5])
        self.assertEqual(
            audited["Session coverage"].tolist(),
            ["Complete dates", "Missing scheduled bar"],
        )
        fields = ["Open", "High", "Low", "Close", "Volume"]
        self.assertTrue(audited.loc[1, fields].isna().all())
        empty = mod.audit_schedule(bars.iloc[:0], schedule)
        self.assertEqual(empty["Sessions"].tolist(), [0, 0])
        self.assertTrue(empty[fields].isna().all().all())
        with self.assertRaisesRegex(
            ValueError, "outside the supplied session schedule"
        ):
            mod.audit_schedule(bars, schedule[1:])

    def test_nullable_bad_quote_prices_are_explicitly_unusable(self):
        frame = pd.DataFrame(
            {
                "Expiry": "2025-02-21",
                "Side": "call",
                "strike": [95, 96, 97, 98, 99],
                "bid": pd.Series([2, 0, 3, 2, pd.NA], dtype="Float64"),
                "ask": pd.Series([2, 1, 2, float("inf"), 4], dtype="Float64"),
                "Bid available": "2025-02-04T14:59:59+00:00",
                "Ask available": "2025-02-04T14:59:59+00:00",
                "Decision time": "2025-02-04T15:00:00+00:00",
            }
        )
        rows = lesson(43).explore(frame)
        self.assertEqual(
            rows["Quote price status"].tolist(),
            [
                "Valid displayed prices",
                "Nonpositive bid",
                "Crossed quote",
                "Nonfinite side",
                "Missing side",
            ],
        )
        self.assertTrue(rows["Quote time status"].eq("Within time limits").all())
        self.assertEqual(
            rows["Usable quote"].tolist(), [True, False, False, False, False]
        )
        self.assertEqual(rows["Spread / mid %"].iloc[0], 0.0)
        self.assertTrue(rows["Spread / mid %"].iloc[1:].isna().all())

    def test_beta_constant_nonzero_predictor_is_unidentified(self):
        slope = lesson(41).paired_slope
        constant = pd.Series([0.1] * 7)
        varying = pd.Series([-0.1, 0.2, -0.3, 0.4, -0.5, 0.6, -0.7])
        self.assertIsNone(slope(varying, constant))
        self.assertEqual(slope(constant, varying), 0.0)
        near = pd.Series([0.1, 0.1 + 1e-14] * 4)
        self.assertAlmostEqual(slope(near * 2, near), 2)
        with self.assertRaisesRegex(ValueError, "finite, aligned"):
            slope(varying, constant.iloc[::-1])
        with self.assertRaisesRegex(ValueError, "finite, aligned"):
            slope(varying, constant.astype("Float64").mask(constant.index == 3))

    def test_dividend_calendar_distinguishes_absent_rows_from_blank_fields(self):
        run = lesson(35)
        case = run.coverage_case()
        np.testing.assert_allclose(case["Cash / share USD"], [0.50, np.nan, 0.50])
        self.assertEqual(case["Positive events"].tolist(), [1, 1, 1])

        dates = ["2025-03-28", "2025-03-31", "2025-04-01"]
        frame = pd.DataFrame({"Date": dates[:1], "Dividends": [float("nan")]})
        rows = run.audit_sessions(frame, dates)
        self.assertEqual(rows["Missing session bars"].tolist(), [1, 1])
        self.assertEqual(rows["Missing dividend fields"].tolist(), [1, 0])
        self.assertTrue(rows["Cash / share USD"].isna().all())
        self.assertEqual(
            run.audit_sessions(frame.iloc[:0], dates)["Missing session bars"].tolist(),
            [2, 1],
        )
        with self.assertRaisesRegex(ValueError, "outside the supplied schedule"):
            run.audit_sessions(frame, dates[1:])

    def test_quarterly_distributions_do_not_sum_across_missing_events(self):
        frame = pd.DataFrame(
            {
                "Date": ["2025-01-06", "2025-01-07", "2025-01-08"],
                "Dividends": [0, np.nan, 1],
            }
        )
        quarter = lesson(35).explore(frame).iloc[0]
        self.assertEqual(quarter["Bars with data"], 2)
        self.assertEqual(quarter["Positive events"], 1)
        with self.subTest(field="cash total"):
            self.assertTrue(pd.isna(quarter["Cash / share USD"]))
        with self.subTest(field="missing count"):
            self.assertEqual(quarter["Missing dividend fields"], 1)
            self.assertEqual(quarter["Invalid dividend fields"], 0)

    def test_dividend_ledger_does_not_treat_boolean_flags_as_cash(self):
        run = lesson(35)
        dates = ["2025-03-26", "2025-03-27", "2025-03-28"]
        for flag in (True, False, np.bool_(True)):
            frame = pd.DataFrame({"Date": dates, "Dividends": [0, 0.50, flag]})
            for report in (run.explore(frame), run.audit_sessions(frame, dates)):
                row = report.iloc[0]
                self.assertEqual(row["Bars with data"], 2)
                self.assertEqual(row["Missing dividend fields"], 0)
                self.assertEqual(row["Invalid dividend fields"], 1)
                self.assertEqual(row["Positive events"], 1)
                self.assertTrue(pd.isna(row["Cash / share USD"]))

        zero = frame.assign(Dividends=[0, 0.50, 0])
        self.assertEqual(
            run.audit_sessions(zero, dates)["Cash / share USD"].item(), 0.50
        )

    def test_dividend_ledger_separates_invalid_and_missing_fields(self):
        dates = [f"2025-01-{day:02d}" for day in range(6, 12)] + ["2025-04-01"]
        frame = pd.DataFrame(
            {"Date": dates, "Dividends": [0, pd.NA, 1.5, -1, float("inf"), "?", 0]}
        )
        quarters = lesson(35).explore(frame.iloc[::-1]).set_index("Quarter")
        first, second = quarters.loc["2025Q1"], quarters.loc["2025Q2"]
        self.assertEqual(first["Bars with data"], 2)
        self.assertEqual(first["Missing dividend fields"], 1)
        self.assertEqual(first["Invalid dividend fields"], 3)
        self.assertEqual(first["Positive events"], 1)
        self.assertTrue(pd.isna(first["Cash / share USD"]))
        self.assertEqual(second["Cash / share USD"], 0)

    def test_week_without_closes_is_not_a_week_without_sessions(self):
        frame = pd.DataFrame(
            {
                "Date": ["2025-01-06", "2025-01-07", "2025-01-21"],
                "Open": 10,
                "High": 12,
                "Low": 9,
                "Close": [np.nan, np.nan, 11],
                "Volume": 50,
            }
        )
        weeks = lesson(4).explore(frame.iloc[::-1]).set_index("Week ending")
        self.assertEqual(weeks.Sessions.to_dict(), {"2025-01-10": 2, "2025-01-24": 1})
        self.assertTrue(pd.isna(weeks.Close.iloc[0]))
        self.assertEqual(weeks.Volume.iloc[0], 100)
        with self.assertRaises(ValueError):
            lesson(4).explore(pd.concat([frame, frame.iloc[:1]]))

    def test_replay_sorts_real_session_dates_not_arbitrary_labels(self):
        f = pd.DataFrame(
            {
                "Date": ["2025-01-03", "2025-01-02"],
                "Ticker": "SPY",
                **{field: 100 for field in tr.FIELDS},
            }
        )
        self.assertEqual(
            tr.checked_bars(f).index.tolist(), ["2025-01-02", "2025-01-03"]
        )
        for bad in ["2025-02-30", "2025-1-2", None]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                tr.checked_bars(f.assign(Date=[bad, "2025-01-03"]))
        with self.assertRaises(ValueError):
            tr.checked_bars(f.assign(Date=pd.to_datetime(f.Date)))

    def test_two_asset_allocations_follow_ticker_labels_not_column_position(self):
        frame = prices()
        for number in (75, 78):
            with self.subTest(lesson=number):
                module = lesson(number)
                pd.testing.assert_frame_equal(
                    module.explore(frame), module.explore(frame[["Date", "TLT", "SPY"]])
                )

    def test_return_statistics_need_at_least_two_observed_returns(self):
        for length in (1, 2):
            with self.subTest(closes=length), self.assertRaises(ValueError):
                q.returns(prices().iloc[:length])

    def test_quant_dates_must_be_real_iso_calendar_dates(self):
        for date in ("not-a-date", "2024-02-30", "2024-1-2"):
            frame = prices()
            frame.loc[0, "Date"] = date
            with self.subTest(date=date), self.assertRaises(ValueError):
                q.prices(frame)

    def test_quant_panels_cannot_have_duplicate_asset_labels(self):
        frame = prices().rename(columns={"TLT": "SPY"})
        with self.assertRaises(ValueError):
            q.prices(frame)

    def test_portfolio_book_rejects_invalid_returns_and_nonchronological_rows(self):
        valid = pd.DataFrame({"SPY": [0.01, -0.01, 0.02]}, index=["a", "b", "c"])
        invalid = [
            valid.assign(SPY=[0.01, value, 0.02])
            for value in (np.nan, np.inf, -1, -1.1)
        ]
        invalid += [valid.set_axis(["a", "a", "c"]), valid.iloc[::-1]]
        for frame in invalid:
            target = pd.DataFrame({"SPY": [1.0]}, index=[frame.index[0]])
            with self.subTest(
                returns=frame.to_dict("list"), dates=frame.index.tolist()
            ):
                with self.assertRaises(ValueError):
                    q.account(frame, target)

    def test_portfolio_book_retains_long_only_target_validation(self):
        returns = pd.DataFrame({"SPY": [0.01]}, index=["a"])
        for weight in (-0.1, 1.1, np.nan, np.inf):
            target = pd.DataFrame({"SPY": [weight]}, index=["a"])
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                q.account(returns, target)

    def test_portfolio_book_distinguishes_sparse_targets_from_nullable_missing_cells(
        self,
    ):
        returns = pd.DataFrame(
            {"SPY": [0.10, 0.20], "TLT": [0.0, -0.10]},
            index=["a", "b"],
            dtype="Float64",
        )
        target = pd.DataFrame(
            {"SPY": [1.0], "TLT": [0.0]}, index=["a"], dtype="Float64"
        )

        # An omitted target date means hold the previous allocation.
        result = q.account(returns, target)
        np.testing.assert_allclose(result["Net"], [0.10, 0.20])
        np.testing.assert_allclose(result["Traded"], [1.0, 0.0])

        missing_return = returns.copy()
        missing_return.at["b", "SPY"] = pd.NA
        with self.assertRaisesRegex(ValueError, "finite returns"):
            q.account(missing_return, target)

        # A partially specified target is not a hold instruction or a zero weight.
        incomplete = target.reindex(returns.index)
        incomplete.at["b", "SPY"] = 0.5
        with self.assertRaisesRegex(ValueError, "finite long-only weights"):
            q.account(returns, incomplete)

    def test_trade_book_rejects_invalid_costs(self):
        days = pd.DataFrame(
            {"Signal close USD": [100.0], "Open USD": [100.0], "Close USD": [101.0]}
        )
        for fee in (-1, np.nan, np.inf, 10_000, 20_000):
            with self.subTest(fee=fee), self.assertRaises(ValueError):
                tr.account(days, [1.0], fee_bp=fee)

    def test_trade_book_rejects_invalid_prices_and_allocations(self):
        days = pd.DataFrame(
            {"Signal close USD": [100.0], "Open USD": [100.0], "Close USD": [101.0]}
        )
        for column in days.columns:
            for value in (0, -1, np.nan, np.inf):
                changed = days.copy()
                changed.loc[0, column] = value
                with (
                    self.subTest(column=column, price=value),
                    self.assertRaises(ValueError),
                ):
                    tr.account(changed, [1.0])
        for allocation in (-0.1, 1.1, np.nan, np.inf):
            with self.subTest(allocation=allocation), self.assertRaises(ValueError):
                tr.account(days, [allocation])

    def test_trade_book_rejects_misaligned_labeled_allocations(self):
        days = pd.DataFrame(
            {
                "Signal close USD": [100.0, 100.0],
                "Open USD": [100.0, 100.0],
                "Close USD": [101.0, 99.0],
            },
            index=["2025-01-02", "2025-01-03"],
        )
        fractions = pd.Series([0.0, 1.0], index=days.index[::-1])
        with self.assertRaises(ValueError):
            tr.account(days, fractions)

    def test_ml_trading_evaluation_stays_inside_2025(self):
        dates = pd.bdate_range("2023-01-02", "2026-01-09")
        rows = pd.DataFrame(0.0, index=dates.strftime("%Y-%m-%d"), columns=tr.X)
        rows["Trade date"] = (dates + pd.offsets.BDay()).strftime("%Y-%m-%d")

        def decide(train, features):
            self.assertGreaterEqual(len(train), 252)
            self.assertEqual(features.columns.tolist(), tr.X)
            return np.zeros(len(features)), np.zeros(len(features))

        result = tr.signals(rows, decide)
        self.assertTrue(result["Trade date"].between("2025-01-01", "2025-12-31").all())
        self.assertTrue((result["Last fit outcome"] < result.index).all())

    def test_option_volume_and_change_in_interest_do_not_identify_trade_mix(self):
        rows = lesson(44).interest_case()
        self.assertEqual(
            rows[["Both open", "Both close", "Mixed"]].values.tolist(),
            [[10, 0, 30], [25, 15, 0]],
        )
        self.assertEqual(
            rows[["Volume", "Start OI", "End OI"]].values.tolist(),
            [[40, 100, 110], [40, 100, 110]],
        )
        self.assertEqual((rows["Both open"] - rows["Both close"]).tolist(), [10, 10])
        feasible = {
            opened
            for opened in range(41)
            for closed in range(41)
            if opened - closed == 10 and opened + closed <= 40
        }
        self.assertEqual((min(feasible), max(feasible)), (10, 25))

    def test_option_activity_keeps_expirations_separate(self):
        frame = pd.DataFrame(
            {
                "Expiry": ["2025-01-17", "2025-02-21", "2025-01-17"],
                "Side": ["call", "call", "put"],
                "strike": [100, 100, 100],
                "volume": [10, 20, 30],
                "openInterest": [20, 100, 100],
            }
        )
        result = lesson(44).explore(frame).set_index(["Expiry", "Side"])
        self.assertEqual(len(result), 3)
        self.assertEqual(result.loc[("2025-01-17", "call"), "Volume / OI"], 0.5)
        self.assertEqual(result.loc[("2025-02-21", "call"), "Volume / OI"], 0.2)

    def test_option_activity_rejects_negative_or_nonfinite_counts(self):
        frame = pd.DataFrame(
            {
                "Expiry": ["2025-01-17"] * 2,
                "Side": ["call"] * 2,
                "strike": [100, 101],
                "volume": [10.0, 20.0],
                "openInterest": [20.0, 100.0],
            }
        )
        for column in ("volume", "openInterest"):
            for invalid in (-1, np.nan, np.inf, -np.inf):
                changed = frame.copy()
                changed.loc[0, column] = invalid
                with self.subTest(column=column, count=invalid):
                    row = lesson(44).explore(changed).iloc[0]
                    self.assertTrue(pd.isna(row["Volume / OI"]))

    def test_declining_annualized_iv_can_have_a_larger_horizon_move(self):
        rows = lesson(46).horizon_case()
        self.assertEqual(rows["Annualized IV %"].tolist(), [30, 20])
        np.testing.assert_allclose(
            rows["Cumulative variance (decimal squared)"],
            [0.3**2 * 7 / 365, 0.2**2 * 30 / 365],
        )
        np.testing.assert_allclose(
            rows["Horizon move scale %"], [4.1545485883, 5.7338217908]
        )

    def test_paired_iv_refuses_a_nullable_strike_instead_of_pairing_on_it(self):
        frame = pd.DataFrame(
            {
                "Expiry": "2025-01-17",
                "Side": ["call", "put"],
                "strike": pd.Series([pd.NA, pd.NA], dtype="Float64"),
                "impliedVolatility": [0.20, 0.25],
            }
        )
        run = lesson(45).explore
        with self.assertRaisesRegex(ValueError, "cannot pair contract"):
            run(frame)
        rows = run(frame.assign(strike=frame["strike"].fillna(100)))
        self.assertAlmostEqual(rows.iloc[0]["Put minus call pp"], 5)

    def test_option_activity_refuses_nullable_strike_before_aggregation(self):
        frame = pd.DataFrame(
            {
                "Expiry": "2025-01-17",
                "Side": "call",
                "strike": pd.Series([100, pd.NA], dtype="Float64"),
                "volume": [10, 2000],
                "openInterest": [20, 100],
            }
        )
        run = lesson(44).explore
        for candidate in (frame, frame.iloc[1:]):
            with self.assertRaisesRegex(ValueError, "invalid expiry, side or strike"):
                run(candidate)
        repaired = frame.assign(strike=frame["strike"].fillna(101))
        self.assertEqual(run(repaired).iloc[0]["Volume"], 2010)

    def test_option_activity_rejects_ambiguous_contract_keys(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(179)
        run = lesson(44).explore
        self.assertEqual(run(frame)["Contracts"].sum(), len(frame))
        repeat = pd.concat([frame, frame.iloc[[0]]], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "duplicate contract key"):
            run(repeat)
        with self.assertRaisesRegex(ValueError, "identify each contract"):
            run(frame.drop(columns="strike"))
        for key, value in (("Expiry", None), ("Side", "unknown"), ("strike", np.inf)):
            amended = frame.copy()
            if key == "strike":
                amended[key] = amended[key].astype(float)
            amended.loc[0, key] = value
            with (
                self.subTest(key=key),
                self.assertRaisesRegex(ValueError, "invalid expiry, side or strike"),
            ):
                run(amended)

    def test_infinite_option_quotes_are_unavailable(self):
        frame = pd.DataFrame(
            {
                "Expiry": ["2025-01-17"] * 3,
                "Side": ["call"] * 3,
                "strike": [100, 101, 102],
                "bid": [1, 2, np.inf],
                "ask": [3, np.inf, np.inf],
                "impliedVolatility": [0, np.inf, -0.1],
            }
        )
        with self.subTest(lesson=11):
            chain = lesson(11).explore(frame.copy())
            self.assertEqual(chain["Mid USD"].iloc[0], 2)
            self.assertTrue(chain["Mid USD"].iloc[1:].isna().all())
            self.assertTrue(chain["Quoted IV %"].isna().all())
        with self.subTest(lesson=43):
            spreads = lesson(43).explore(frame.copy())
            self.assertEqual(spreads["Usable quote"].tolist(), [True, False, False])
            self.assertTrue(spreads["Spread / mid %"].iloc[1:].isna().all())

    def test_cash_inclusive_return_does_not_double_count_dividends_or_guess_missing_actions(
        self,
    ):
        from examples.practice_data import practice_frame

        frame = practice_frame(2)
        run = lesson(2).explore
        rows = run(frame.iloc[::-1]).set_index("Date")
        day = rows.loc["2025-03-19"]
        self.assertAlmostEqual(day["Close change %"], -2)
        self.assertAlmostEqual(day["Dividend contribution pp"], 2)
        self.assertEqual(day["Cash-inclusive return %"], 0)
        self.assertEqual(day["Adj Close change %"], 0)
        self.assertTrue(pd.isna(rows.at["2025-03-20", "Cash-inclusive return %"]))
        self.assertTrue(pd.notna(rows.at["2025-03-20", "Close change %"]))
        self.assertEqual(
            rows.at["2025-03-21", "Reconstruction status"],
            "Split or unknown split status",
        )
        self.assertTrue(pd.isna(rows.at["2025-03-21", "Cash-inclusive return %"]))
        self.assertEqual(rows.at["2025-03-24", "Dividend contribution pp"], 0)
        self.assertAlmostEqual(rows.at["2025-03-24", "Cash-inclusive return %"], 1)
        frame.loc[0, "Close"] = None
        bad = run(frame).set_index("Date").loc["2025-03-19"]
        self.assertEqual(bad["Reconstruction status"], "Missing close pair")
        self.assertTrue(pd.isna(bad["Cash-inclusive return %"]))

    def test_dividend_lesson_compares_price_series_independently(self):
        frame = pd.DataFrame(
            {
                "Date": ["2025-03-20", "2025-03-18", "2025-03-19", "2025-03-21"],
                "Close": [None, 100, 98, 99],
                "Adj Close": [99, 98, 98, 99],
                "Dividends": [0, 0, 2, 0],
                "Stock Splits": 0,
            }
        )
        rows = lesson(2).explore(frame).set_index("Date")
        ex_date = rows.loc["2025-03-19"]
        self.assertAlmostEqual(ex_date["Close change %"], -2)
        self.assertEqual(ex_date["Adj Close change %"], 0)
        self.assertEqual(ex_date["Cash-inclusive return %"], 0)
        self.assertTrue(rows.loc["2025-03-20":, "Close change %"].isna().all())
        self.assertTrue(rows.loc["2025-03-20":, "Cash-inclusive return %"].isna().all())
        self.assertAlmostEqual(rows.at["2025-03-20", "Adj Close change %"], 100 / 98)
        self.assertEqual(rows.at["2025-03-21", "Adj Close change %"], 0)

    def test_call_spread_fetch_does_not_rank_put_only_strikes(self):
        from types import SimpleNamespace

        run = lesson(43)
        chain = SimpleNamespace(
            underlying={"regularMarketPrice": 100},
            calls=pd.DataFrame(
                {"strike": [90, 110], "bid": [1.0, 0.0], "ask": [2.0, 3.0]}
            ),
            puts=pd.DataFrame({"strike": range(97, 104), "bid": 1.0, "ask": 2.0}),
        )
        with patch.object(run.yf, "Ticker") as ticker:
            stock = ticker.return_value
            stock.options = ("2026-12-04",)
            stock.option_chain.return_value = chain
            rows, _, _ = run.lab.evaluate(
                run.__file__, run.fetch, run.explore, live=True
            )
            stock.option_chain.assert_called_once_with("2026-12-04")
        self.assertEqual(rows["strike"].tolist(), [90, 110])
        self.assertEqual(
            rows["Quote price status"].tolist(),
            ["Valid displayed prices", "Nonpositive bid"],
        )
        self.assertAlmostEqual(rows["Spread / mid %"].iloc[0], 100 / 1.5)
        self.assertTrue(pd.isna(rows["Spread / mid %"].iloc[1]))

    def test_equal_quote_spreads_do_not_imply_equal_filled_cost_or_quantity(self):
        rows = lesson(43).depth_case()
        self.assertEqual(
            rows[["Bid", "Ask", "Requested"]].values.tolist(), [[4.9, 5.1, 10]] * 3
        )
        self.assertEqual(rows["Filled"].tolist(), [10, 10, 5])
        self.assertEqual(rows["Unfilled"].tolist(), [0, 0, 5])
        self.assertEqual(rows["Premium paid USD"].tolist(), [5100, 5240, 2590])
        np.testing.assert_allclose(rows["Average filled price"], [5.1, 5.24, 5.18])
        np.testing.assert_allclose(
            rows["Average filled price"] * rows["Filled"] * 100,
            rows["Premium paid USD"],
        )

    def test_spread_tape_withholds_stale_skewed_and_post_decision_quotes(self):
        from examples.practice_data import practice_frame

        frame = practice_frame(178)
        results = lesson(43).explore(frame.iloc[::-1]).set_index("strike")
        self.assertEqual(results["Usable quote"].tolist(), [True, False, False, False])
        self.assertEqual(
            results["Quote time status"].tolist(),
            [
                "Within time limits",
                "Stale side",
                "Side timestamps too far apart",
                "Side not yet available",
            ],
        )
        self.assertAlmostEqual(results.at[95, "Spread / mid %"], 100 * 0.2 / 7)
        self.assertTrue(results.loc[[100, 102, 105], "Spread / mid %"].isna().all())
        self.assertEqual(results.at[105, "ask"], 1.1)

    def test_spread_tape_time_limits_include_the_boundary_and_require_all_clocks(self):
        from examples.practice_data import practice_frame

        module = lesson(43)
        frame = practice_frame(178)
        frame.loc[0, ["Bid available", "Ask available"]] = [
            "2025-03-07T13:14:00-05:00",
            "2025-03-07T18:14:10Z",
        ]
        self.assertTrue(module.explore(frame).iloc[0]["Usable quote"])
        frame.loc[0, "Bid available"] = None
        row = module.explore(frame).iloc[0]
        self.assertEqual(row["Quote time status"], "Missing quote clock")
        self.assertTrue(pd.isna(row["Spread / mid %"]))
        with self.assertRaisesRegex(ValueError, "all three quote clocks"):
            module.explore(frame.drop(columns="Ask available"))
        frame.loc[0, "Bid available"] = "2025-03-07T18:14:00"
        with self.assertRaisesRegex(ValueError, "explicit UTC offset"):
            module.explore(frame)

    def test_term_structure_assigns_distinct_ordered_expiries_jointly(self):
        choose = lesson(46).choose_expiries
        self.assertEqual(
            choose({"0d": 0, "8d": 8, "1d": 1, "expired": -1}), ("1d", "8d")
        )
        # Joint matching leaves the nearest 7-day match for the month target if it is the longest.
        self.assertEqual(choose({"9d": 9, "1d": 1, "2d": 2}), ("2d", "9d"))
        self.assertEqual(
            choose({"31d": 31, "8d": 8, "29d": 29, "6d": 6}), ("6d", "29d")
        )
        self.assertEqual(choose({"20d": 20, "6d": 6, "7d": 7}), ("7d", "20d"))
        with self.assertRaisesRegex(ValueError, "two distinct future maturities"):
            choose({"0d": 0, "8d": 8})

    def test_term_structure_selects_calls_by_strike_before_screening_iv(self):
        module = lesson(46)
        frame = pd.DataFrame(
            {
                "Expiry": ["2025-03-14"] * 4,
                "Side": ["put", "call", "call", "call"],
                "strike": [100, 101, 99, 103],
                "Spot": [100] * 4,
                "Days": [7] * 4,
                "Target": [7] * 4,
                "impliedVolatility": [0.3, 0.2, np.nan, 0.25],
            }
        )
        row = module.explore(frame.iloc[::-1]).iloc[0]
        self.assertEqual(row["strike"], 99)
        self.assertAlmostEqual(row["Strike vs spot %"], -1)
        self.assertTrue(pd.isna(row["Screened IV %"]))
        with self.assertRaisesRegex(ValueError, "duplicate call"):
            module.explore(pd.concat([frame, frame.iloc[[2]]], ignore_index=True))
        with self.assertRaisesRegex(ValueError, "no eligible listed call"):
            module.explore(frame.iloc[[0]])
        from types import SimpleNamespace

        from chain_input import near_strikes

        stock = SimpleNamespace(
            option_chain=lambda expiry: SimpleNamespace(
                underlying={"regularMarketPrice": 100},
                calls=frame.iloc[1:],
                puts=frame.iloc[:1],
            )
        )
        result = near_strikes(stock, "2025-03-14", width=1, reference_side="call")
        self.assertEqual(result[["Side", "strike"]].values.tolist(), [["call", 99]])

    def test_iv_term_structure_requires_coherent_recorded_maturities(self):
        run = lesson(46)
        frame = pd.DataFrame(
            {
                "Expiry": ["2025-03-14", "2025-04-04"],
                "Side": "call",
                "strike": 100,
                "Spot": 100,
                "Days": [7, 28],
                "Target": [7, 30],
                "impliedVolatility": [0.3, 0.2],
            },
            index=[5, 5],
        )
        self.assertEqual(run.explore(frame.iloc[::-1])["Days"].tolist(), [7, 28])
        for changes, message in (
            ({"Days": [7, -28]}, "positive whole"),
            ({"Days": [7, 28.5]}, "positive whole"),
            ({"Days": [7, float("nan")]}, "positive whole"),
            ({"Expiry": ["2025-03-14", "2025-04-31"]}, "real expiry"),
            ({"Days": [7, 27]}, "share a calendar reference date"),
            ({"Target": [30, 7]}, "short target must expire before"),
            ({"Target": [7, 7]}, "one expiry per target"),
        ):
            with (
                self.subTest(changes=changes),
                self.assertRaisesRegex(ValueError, message),
            ):
                run.explore(frame.assign(**changes))

    def test_paired_iv_keeps_reported_side_when_yfinance_returns_empty_table(self):
        run = lesson(45)
        stock = run.yf.Ticker("SPY")
        expiry = "2026-12-04"
        stock._expirations = {expiry: 1}
        for side, known, missing in (
            ("calls", "Call IV %", "Put IV %"),
            ("puts", "Put IV %", "Call IV %"),
        ):
            with self.subTest(side=side):
                options = {
                    "calls": [],
                    "puts": [],
                    "underlying": {"regularMarketPrice": 100},
                }
                options[side] = [{"strike": 100, "impliedVolatility": 0.25}]
                with (
                    patch.object(run.yf, "Ticker", return_value=stock),
                    patch.object(
                        stock,
                        "_download_options",
                        return_value=options,
                    ),
                ):
                    rows, _, _ = run.lab.evaluate(
                        run.__file__, run.fetch, run.explore, live=True
                    )
                    self.assertEqual(rows[known].item(), 25)
                    self.assertTrue(pd.isna(rows[missing].item()))
                    self.assertTrue(pd.isna(rows["Put minus call pp"].item()))
                    self.assertEqual(
                        rows["Pair check"].item(), "Incomplete pair; gap withheld"
                    )
                    with self.assertRaisesRegex(ValueError, "no rows available"):
                        lesson(44).fetch()
        with (
            patch.object(run.yf, "Ticker", return_value=stock),
            patch.object(
                stock,
                "_download_options",
                return_value={
                    "calls": [],
                    "puts": [],
                    "underlying": {"regularMarketPrice": 100},
                },
            ),
        ):
            with self.assertRaisesRegex(ValueError, "no option contracts"):
                run.fetch()

    def test_paired_and_term_structure_iv_require_finite_positive_values(self):
        for invalid in (0, -1, np.inf, -np.inf, True, np.bool_(False)):
            paired = pd.DataFrame(
                {
                    "Expiry": ["2025-01-17"] * 2,
                    "Side": ["call", "put"],
                    "strike": [100, 100],
                    "impliedVolatility": [invalid, 0.2],
                }
            )
            with self.subTest(lesson=45, iv=invalid):
                row = lesson(45).explore(paired).iloc[0]
                self.assertTrue(pd.isna(row["Call IV %"]))
                self.assertAlmostEqual(row["Put IV %"], 20)
                self.assertTrue(pd.isna(row["Put minus call pp"]))
            term = paired.iloc[[0]].assign(Target=7, Days=7, Spot=100)
            with self.subTest(lesson=46, iv=invalid):
                self.assertTrue(pd.isna(lesson(46).explore(term)["Call IV %"].iloc[0]))

    def test_option_comparisons_never_use_flagged_spot_or_strike(self):
        from types import SimpleNamespace

        from chain_input import near_strikes

        tape = pd.DataFrame(
            {
                "Expiry": "2025-01-17",
                "Days": 7,
                "Target": 7,
                "Side": "call",
                "strike": pd.Series([True, 4], dtype=object),
                "Spot": 2,
                "impliedVolatility": [0.45, 0.2],
            }
        )
        with self.assertRaisesRegex(ValueError, "invalid expiry, side or strike"):
            lesson(45).explore(tape)
        term = lesson(46).explore
        with self.assertRaisesRegex(ValueError, "positive finite spot"):
            term(tape.assign(Spot=True))
        self.assertEqual(term(tape)["strike"].item(), 4)
        self.assertEqual(term(tape.assign(strike=[1, 4]))["strike"].item(), 1)

        expiry = tape["Expiry"].iloc[0]
        stock = SimpleNamespace(
            option_chain=lambda _: SimpleNamespace(
                underlying={"regularMarketPrice": True},
                calls=tape,
                puts=tape.iloc[:0],
            )
        )
        with self.assertRaisesRegex(ValueError, "positive underlying quote"):
            near_strikes(stock, expiry, width=1, reference_side="call")
        stock.option_chain = lambda _: SimpleNamespace(
            underlying={"regularMarketPrice": 2},
            calls=tape,
            puts=tape.iloc[:0],
        )
        self.assertEqual(
            near_strikes(stock, expiry, width=1, reference_side="call")[
                "strike"
            ].item(),
            4,
        )

    def test_training_and_warmup_labs_reject_insufficient_history(self):
        frame = pd.DataFrame(
            {
                "Date": ["2024-01-02", "2024-01-03", "2024-01-04"],
                "SPY": [100.0, 101.0, 99.0],
                "QQQ": [100.0, 102.0, 98.0],
            }
        )
        for number in (70, 84, 91, 94, 99):
            with self.subTest(lesson=number), self.assertRaises(ValueError):
                lesson(number).explore(frame.copy())

    def test_valuation_scenarios_require_one_finite_snapshot(self):
        frame = pd.DataFrame(
            [
                {
                    "Ticker": "MSFT",
                    "Horizon": "+1y",
                    "Basis": "normalized USD",
                    "Session": "2025-01-10",
                    "Close": 100.0,
                    "low": 3.0,
                    "avg": 4.0,
                    "high": 5.0,
                }
            ]
        )
        run = lesson(102).explore
        self.assertEqual(run(frame).loc[1, "Implied USD"], 100)
        for invalid, reason in (
            (pd.concat([frame, frame], ignore_index=True), "exactly one"),
            (frame.assign(Close=np.inf), "positive MSFT close"),
            (frame.assign(Ticker="AAPL"), "MSFT"),
            (frame.assign(Horizon="0y"), r"FY\+1 horizon"),
            (frame.assign(Basis="normalized EUR"), "normalized USD basis"),
            (
                frame.assign(Basis=pd.Series([pd.NA], dtype="string")),
                "normalized USD basis",
            ),
            (frame.drop(columns="Horizon"), r"FY\+1 horizon"),
            (frame.assign(Session="2025-02-30"), "valid price session"),
        ):
            with (
                self.subTest(frame=invalid.to_dict("list")),
                self.assertRaisesRegex(ValueError, reason),
            ):
                run(invalid)

    def test_bar_audit_calendar_withholds_moves_across_a_missing_scheduled_date(self):
        lab = lesson(47)
        raw, scheduled = lab.calendar_case()
        self.assertAlmostEqual(raw.at[1, "Observed close move %"], 10)
        scheduled = scheduled.set_index("Date")
        self.assertEqual(
            scheduled.at["2025-03-04", "Price move status"], "Missing scheduled bar"
        )
        self.assertTrue(pd.isna(scheduled.at["2025-03-04", "Observed close move %"]))
        self.assertEqual(
            scheduled.at["2025-03-05", "Price move status"],
            "Previous price bar withheld",
        )
        self.assertTrue(pd.isna(scheduled.at["2025-03-05", "Observed close move %"]))
        self.assertAlmostEqual(
            scheduled.at["2025-03-06", "Observed close move %"], 100 * (112 / 110 - 1)
        )
        tape = pd.DataFrame(
            {
                "Date": ["2025-03-06"],
                "Open": [112],
                "High": [112],
                "Low": [112],
                "Close": [112],
                "Volume": [100],
            }
        )
        with self.assertRaisesRegex(ValueError, "outside the supplied calendar"):
            lab.explore(tape, sessions=["2025-03-04"])
        with self.assertRaisesRegex(ValueError, "unique valid"):
            lab.explore(tape, sessions=["2025-03-06"] * 2)

    def test_nonfinite_peer_inputs_cannot_create_valuation_multiples(self):
        frame = pd.DataFrame(
            {
                "Ticker": ["A", "B", "C"],
                "Session": ["2025-01-10"] * 3,
                "Horizon": "+1y",
                "Basis": "normalized USD",
                "Close": [100.0, 200.0, 600.0],
                "avg": [10.0, 10.0, 10.0],
            }
        )
        for column in ("Close", "avg"):
            invalid = frame.copy()
            invalid.loc[1, column] = np.inf
            result = lesson(101).explore(invalid).set_index("Ticker")
            with self.subTest(column=column):
                self.assertTrue(pd.isna(result.loc["B", "Forward P/E"]))
                self.assertTrue(result["Premium %"].isna().all())
