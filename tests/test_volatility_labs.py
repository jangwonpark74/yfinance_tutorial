"""Counterexamples for index units, trading clocks and realized-variance measurement."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import pandas as pd
from test_course import load, original_example


def lesson(n):
    return load(original_example(n))


class VolatilityLabs(unittest.TestCase):
    def test_vix_is_an_annual_percent_not_a_monthly_move_or_a_price_return(self):
        sample = pd.DataFrame(
            {
                "Date": ["2024-06-03", "2024-06-04", "2024-06-05"],
                "^VIX": [20.0, 30.0, None],
                "^GSPC": [5000.0, 5000.0, 5000.0],
            }
        )
        rows = lesson(158).explore(sample)
        np.testing.assert_allclose(
            rows["30d move %"][:2], np.array([20.0, 30.0]) * np.sqrt(30 / 365)
        )
        self.assertAlmostEqual(rows["SPX move pts"].iloc[0], 286.69108954)
        self.assertTrue(pd.isna(rows["SPX move pts"].iloc[2]))
        with self.assertRaises(ValueError):
            lesson(158).explore(sample.assign(**{"^VIX": [20.0, np.inf, 10.0]}))

    def test_vix_move_scale_does_not_determine_probability_inside_it(self):
        report = lesson(158).range_case()
        np.testing.assert_allclose(report["30d SD %"], [20 * np.sqrt(30 / 365)] * 2)
        np.testing.assert_allclose(
            report["Nonzero move %"], 20 * np.sqrt(30 / 365) / np.sqrt([0.5, 0.1])
        )
        self.assertEqual(report["Inside one SD %"].tolist(), [50.0, 90.0])

    def test_flat_intraday_ranges_can_hide_overnight_risk_and_a_missing_close_breaks_the_window(
        self,
    ):
        # All the variation occurs between sessions, without any intraday range.
        close = np.ones(22) * 100
        close[1::2] = 110
        sample = pd.DataFrame(
            {
                "Date": pd.bdate_range("2024-06-03", periods=22).strftime("%Y-%m-%d"),
                "Close": close,
                "High": close,
                "Low": close,
            }
        )
        run = lesson(159).explore
        rows = run(sample)
        self.assertEqual(rows.Date.iloc[0], sample.Date.iloc[20])
        np.testing.assert_allclose(
            rows["Close vol %"],
            np.std(np.diff(np.log(close[:21])), ddof=1) * np.sqrt(252) * 100,
        )
        self.assertTrue(rows["Range vol %"].eq(0).all())
        sample["High"] = close * 1.02
        self.assertAlmostEqual(
            run(sample)["Range vol %"].iloc[0],
            100 * np.sqrt(252 / (4 * np.log(2))) * np.log(1.02),
        )
        sample.loc[5, "Close"] = np.nan
        self.assertTrue(run(sample)["Close vol %"].isna().all())
        self.assertTrue(run(sample)["Range vol %"].notna().all())
        with self.assertRaises(ValueError):
            run(sample.assign(Low=120.0))

    def test_range_calendar_distinguishes_a_missing_bar_from_a_closure_and_recovers(
        self,
    ):
        run = lesson(159)
        case = run.calendar_case().set_index("Calendar")
        self.assertEqual(case.Date.nunique(), 1)
        stats = ["Close vol %", "Range vol %", "Close minus range pp"]
        self.assertTrue(case.loc["Missing scheduled bar", stats].isna().all())
        self.assertTrue(case.loc["Scheduled closure", stats].notna().all())
        self.assertAlmostEqual(
            case.loc["Scheduled closure", "Range vol %"],
            100 * np.sqrt(252 / (4 * np.log(2))) * np.log(1.01 / 0.99),
        )

        dates = pd.bdate_range("2024-06-03", periods=30).strftime("%Y-%m-%d")
        sample = pd.DataFrame(
            {"Date": dates, "High": 101.0, "Low": 99.0, "Close": 100.0}
        )
        audit = run.explore(
            sample.drop(index=5), expected_sessions=dates[::-1]
        ).set_index("Date")
        self.assertTrue(audit.loc[dates[24], stats].isna().all())
        self.assertTrue(pd.isna(audit.loc[dates[25], "Close vol %"]))
        self.assertTrue(pd.notna(audit.loc[dates[25], "Range vol %"]))
        self.assertTrue(audit.loc[dates[26], stats].notna().all())
        with self.assertRaisesRegex(
            ValueError, "outside the supplied session calendar"
        ):
            run.explore(sample, expected_sessions=dates.delete(5))

    def test_close_and_range_measures_detect_different_variation(self):
        result = lesson(159).path_case().set_index("Path")
        jump, swing = result.loc["Between-session jumps"], result.loc["Intraday swings"]
        self.assertAlmostEqual(
            jump["Close vol %"], 100 * np.sqrt(252 * 20 / 19) * np.log(1.01)
        )
        self.assertEqual(jump["Range vol %"], 0.0)
        self.assertEqual(swing["Close vol %"], 0.0)
        self.assertAlmostEqual(
            swing["Range vol %"],
            100 * np.sqrt(252 / (4 * np.log(2))) * np.log(100.5 / 99.5),
        )
        np.testing.assert_allclose(
            result["Close minus range pp"],
            result["Close vol %"] - result["Range vol %"],
        )

    def test_forward_variance_uses_the_exact_thirty_calendar_days_and_keeps_unscored_origins(
        self,
    ):
        dates = pd.bdate_range("2024-06-03", periods=27).strftime("%Y-%m-%d")
        close = np.full(len(dates), 100.0)
        close[1:] *= np.exp(0.02)  # one two-percent log move, then flat
        sample = pd.DataFrame({"Date": dates, "KOSPI 200": close, "VKOSPI": 20.0})
        run = lesson(160).explore
        rows = run(sample).set_index("Origin")
        row = rows.loc["2024-06-03"]
        self.assertEqual(
            (row["Expiry"], row["Status"], row["Returns"]), ("2024-07-03", "scored", 22)
        )
        self.assertAlmostEqual(row["Realized vol %"] ** 2, 365 / 30 * 2**2)
        self.assertAlmostEqual(row["Variance gap pt²"], 20**2 - 365 / 30 * 2**2)
        self.assertEqual(
            rows.loc["2024-06-06", "Status"], "no expiry close"
        )  # Saturday
        self.assertEqual(rows.iloc[-1].Status, "beyond sample")
        self.assertTrue(pd.isna(rows.iloc[-1]["Variance gap pt²"]))
        sample.loc[1, "KOSPI 200"] = 50.0  # change the outcome, not the origin quote
        changed = run(sample).iloc[0]
        self.assertEqual(changed["VKOSPI pts"], row["VKOSPI pts"])
        self.assertLess(changed["Variance gap pt²"], 0)
        sample.loc[1, "KOSPI 200"] = np.nan
        self.assertEqual(run(sample).iloc[0]["Status"], "incomplete price path")

    def test_vkospi_overlap_counts_shared_returns_not_shared_boundary_prices(self):
        audit = lesson(160).overlap_audit
        dates = pd.bdate_range("2024-06-03", end="2024-08-02").strftime("%Y-%m-%d")
        origins = ["2024-06-03", "2024-06-04", "2024-07-03"]
        tape = pd.DataFrame(
            {
                "Date": dates,
                "KOSPI 200": np.where(dates >= "2024-07-03", 100 * np.exp(0.02), 100.0),
                "VKOSPI": np.where(dates.isin(origins), 20.0, np.nan),
            }
        )
        focus = dict(origin="2024-06-03", return_date="2024-07-03")
        row = audit(tape.iloc[::-1], **focus).iloc[0]
        self.assertEqual(row["Scored windows"], 3)
        self.assertEqual(row["Windows using return"], 2)
        self.assertEqual(row["Return-disjoint windows"], 2)
        self.assertEqual(row["Min adjacent shared returns"], 1)
        self.assertEqual(row["Max adjacent shared returns"], 21)
        self.assertAlmostEqual(row["Return contribution pt²"], 365 / 30 * 4)
        self.assertAlmostEqual(row["Share of focus variance %"], 100.0)
        no_share = audit(tape, origin="2024-07-03", return_date="2024-07-03").iloc[0]
        self.assertTrue(pd.isna(no_share["Share of focus variance %"]))
        zero = audit(tape, origin="2024-07-03", return_date="2024-07-04").iloc[0]
        self.assertEqual(zero["Return contribution pt²"], 0.0)
        self.assertTrue(pd.isna(zero["Share of focus variance %"]))
        tape.loc[tape.Date.eq("2024-06-12"), "KOSPI 200"] = np.nan
        incomplete = audit(tape, **focus).iloc[0]
        self.assertEqual(incomplete["Scored windows"], 1)
        self.assertEqual(incomplete["Windows using return"], 0)
        self.assertTrue(pd.isna(incomplete["Min adjacent shared returns"]))
        self.assertTrue(pd.isna(incomplete["Share of focus variance %"]))

    def test_forward_variance_keeps_a_session_that_both_price_sources_omit(self):
        from examples.practice_data import practice_frame

        tape = practice_frame(78)
        run = lesson(160).explore
        first = run(tape.iloc[::-1]).set_index("Origin").loc["2024-06-03"]
        self.assertEqual((first["Status"], first["Returns"]), ("scored", 21))
        self.assertAlmostEqual(
            first["Realized var pt²"], 365 / 30 * 2 * (100 * np.log(1.1)) ** 2
        )
        missing = tape["Record"].eq("observation") & tape["Date"].eq("2024-06-04")
        edited = tape.loc[~missing]
        result = run(edited).set_index("Origin").loc["2024-06-03"]
        self.assertEqual(result["Expiry"], "2024-07-03")
        self.assertEqual(result["Status"], "missing expected close")
        self.assertEqual(result["Implied var pt²"], 400)
        self.assertTrue(pd.isna(result["Returns"]))
        self.assertTrue(pd.isna(result["Realized var pt²"]))
        self.assertTrue(pd.isna(result["Variance gap pt²"]))
        observed = edited.loc[edited["Record"].eq("observation")].drop(columns="Record")
        fallback = run(observed).set_index("Origin").loc["2024-06-03"]
        self.assertEqual(fallback["Calendar basis"], "Unverified observed rows")
        self.assertEqual(fallback["Variance gap pt²"], 400)

    def test_calendar_distinguishes_a_closed_expiry_from_a_missing_expected_close(self):
        from examples.practice_data import practice_frame

        tape = practice_frame(78)
        run = lesson(160).explore
        deleted = tape["Record"].eq("observation") & tape["Date"].eq("2024-07-03")
        checked = run(tape.loc[~deleted]).set_index("Origin")
        for origin, end, status in (
            ("2024-06-03", "2024-07-03", "missing expected expiry close"),
            ("2024-06-07", "2024-07-07", "expiry not a scheduled session"),
        ):
            row = checked.loc[origin]
            self.assertEqual((row["Expiry"], row["Status"]), (end, status))
            self.assertEqual(row["Implied var pt²"], 400.0)
            self.assertTrue(
                row[["Returns", "Realized var pt²", "Variance gap pt²"]].isna().all()
            )
        no_calendar = tape.loc[tape["Record"].eq("observation") & ~deleted].drop(
            columns="Record"
        )
        observed = run(no_calendar).set_index("Origin")
        self.assertEqual(
            observed.loc[["2024-06-03", "2024-06-07"], "Status"].tolist(),
            ["no expiry close", "no expiry close"],
        )

    def test_forward_variance_rejects_conflicting_calendar_records(self):
        from examples.practice_data import practice_frame

        tape = practice_frame(78)
        run = lesson(160).explore
        without_one_session = tape.loc[
            ~(tape["Record"].eq("session") & tape["Date"].eq("2024-06-04"))
        ]
        with self.assertRaisesRegex(ValueError, "outside supplied session calendar"):
            run(without_one_session)
        duplicate = pd.concat([tape, tape.loc[tape["Record"].eq("session")].head(1)])
        with self.assertRaisesRegex(ValueError, "unique observed session dates"):
            run(duplicate)

    def test_seoul_can_only_use_an_earlier_us_close_and_a_stale_quote_is_not_a_pair(
        self,
    ):
        sample = pd.DataFrame(
            {
                "Date": [
                    "2024-06-03",
                    "2024-06-04",
                    "2024-06-07",
                    "2024-06-11",
                    "2024-06-12",
                ],
                "^VIX": [100.0, None, 10.0, None, None],
                "VKOSPI": [20.0, 21.0, None, 22.0, 23.0],
            }
        )
        run = lesson(161).explore
        rows = run(sample).set_index("Seoul date")
        self.assertTrue(pd.isna(rows.iloc[0]["Gap pts"]))
        self.assertEqual(rows.loc["2024-06-04", "Gap pts"], -79)
        self.assertEqual(
            rows.loc["2024-06-11", ["US close date", "Age days", "Gap pts"]].tolist(),
            ["2024-06-07", 4, 12],
        )
        self.assertEqual(rows.loc["2024-06-12", "Status"], "stale VIX")
        self.assertTrue(pd.isna(rows.loc["2024-06-12", "Gap pts"]))
        sample.loc[3, "^VIX"] = 99.0
        self.assertEqual(
            run(sample).set_index("Seoul date").loc["2024-06-11", "Gap pts"], 12
        )

    def test_seoul_calendar_distinguishes_missing_prior_vix_from_a_us_closure(self):
        run = lesson(161).explore
        rows = pd.DataFrame(
            {
                "Date": ["2024-06-03", "2024-06-04", "2024-06-05", "2024-06-06"],
                "^VIX": [18.0, np.nan, 99.0, np.nan],
                "VKOSPI": [20.0, 24.0, 26.0, 27.0],
            }
        )
        days = rows.Date.tolist()[:3]
        checked = run(rows, expected_us_sessions=days).set_index("Seoul date")
        self.assertEqual(checked.at["2024-06-03", "Status"], "no prior scheduled VIX")
        row = checked.loc["2024-06-05"]
        self.assertEqual(
            (row["Expected US session"], row["US close date"], row["Last VIX pts"]),
            ("2024-06-04", "2024-06-03", 18.0),
        )
        self.assertEqual(row["Status"], "missing scheduled VIX")
        self.assertTrue(pd.isna(row["Gap pts"]))
        self.assertEqual(checked.at["2024-06-06", "Gap pts"], 27.0 - 99.0)
        closure = run(rows, expected_us_sessions=[days[0], days[2]]).set_index(
            "Seoul date"
        )
        self.assertEqual(closure.at["2024-06-05", "Expected US session"], "2024-06-03")
        self.assertEqual(closure.at["2024-06-05", "Gap pts"], 8.0)
        self.assertEqual(
            run(rows).set_index("Seoul date").at["2024-06-05", "Gap pts"], 8.0
        )
        with self.assertRaisesRegex(ValueError, "outside supplied US session calendar"):
            run(rows, expected_us_sessions=days[:2])

    def test_seoul_retains_korean_marks_when_the_entire_us_tape_is_missing(self):
        run = lesson(161).explore
        sample = pd.DataFrame(
            {
                "Date": ["2024-06-03", "2024-06-04"],
                "^VIX": [None, None],
                "VKOSPI": [20.0, 24.0],
            }
        )
        rows = run(sample)
        self.assertEqual(rows["Status"].tolist(), ["no prior VIX", "no prior VIX"])
        checked = run(sample, expected_us_sessions=["2024-06-03"])
        self.assertEqual(
            checked["Status"].tolist(),
            ["no prior scheduled VIX", "missing scheduled VIX"],
        )
        self.assertEqual(checked.at[1, "Expected US session"], "2024-06-03")
        for tape in (rows, checked):
            self.assertEqual(tape["Seoul date"].tolist(), sample["Date"].tolist())
            self.assertEqual(tape["VKOSPI pts"].tolist(), [20.0, 24.0])
            self.assertTrue(
                tape[["Last VIX pts", "US close date", "Age days", "Gap pts"]]
                .isna()
                .all()
                .all()
            )
        with self.assertRaisesRegex(ValueError, "finite and positive"):
            run(sample.assign(**{"^VIX": [None, 0.0]}))
        with self.assertRaisesRegex(
            ValueError, "need distinct series with observations"
        ):
            run(sample.assign(VKOSPI=None))

    def test_kred_observations_are_bound_to_the_identified_chart_not_all_dates_on_the_page(
        self,
    ):
        from volatility_input import read_kred

        def chart(ticker, rows):
            obj = {"info": {"ticker": ticker, "unit": "%"}, "initialData": rows}
            chunk = (
                'a:["$","chart",null,' + json.dumps(obj, separators=(",", ":")) + "]\n"
            )
            return "<script>self.__next_f.push(" + json.dumps([1, chunk]) + ")</script>"

        dated = [{"date": "2024-06-03", "value": 19.0}]
        other = chart("KRSVIX", [{"date": "2024-06-03", "value": 88.0}])
        self.assertEqual(
            read_kred(other + chart("KRVKOSPI", dated)).loc["2024-06-03"], 19.0
        )
        for invalid in (other + "<h1>KRVKOSPI</h1>", chart("KRVKOSPI", dated * 2)):
            with self.assertRaises(ValueError):
                read_kred(invalid)

    def test_non_yahoo_provider_survives_record_replay_and_a_failed_refresh(self):
        import lab

        mod = lesson(160)
        sample = pd.DataFrame(
            {"Date": ["2024-06-03"], "VKOSPI": [20.0], "KOSPI 200": [400.0]}
        )
        with TemporaryDirectory() as tmp, patch.object(lab, "ROOT", Path(tmp)):
            _, _, live = lab.evaluate(
                mod.__file__,
                lambda: sample,
                lambda f: f,
                record=True,
                provider=mod.DATA_PROVIDER,
            )
            path = Path(tmp, "samples", Path(mod.__file__).stem + ".json")
            capture = path.read_bytes()
            meta = json.loads(capture)
            self.assertEqual(meta["provider"], mod.DATA_PROVIDER)
            self.assertNotIn("yfinance_version", meta)
            _, _, saved = lab.evaluate(
                mod.__file__, None, lambda f: f, provider=mod.DATA_PROVIDER
            )
            for name in (saved, live):
                self.assertIn("KRED", name)
                self.assertIn("Naver", name)
                self.assertNotIn("Yahoo", name)
            with self.assertRaises(ValueError):
                lab.evaluate(
                    mod.__file__,
                    pd.DataFrame,
                    lambda f: f,
                    record=True,
                    provider=mod.DATA_PROVIDER,
                )
            self.assertEqual(path.read_bytes(), capture)
