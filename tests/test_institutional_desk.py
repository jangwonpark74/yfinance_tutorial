"""Independent desk checks using deliberately small, hand-reconcilable markets."""

import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd
from test_course import EXAMPLES, load


def run(n, frame):
    (path,) = EXAMPLES.glob(f"{n}_*.py")
    return load(path).explore(frame)


def market():
    return pd.DataFrame(
        {
            "Date": ["2024-10-01", "2024-10-02", "2024-10-03"],
            "^FVX": [4.0, 4.1, 4.0],
            "^TNX": [4.0, 4.2, 4.0],
            "^TYX": [4.0, 4.6, 4.0],
            "SPY": [100, 110, 99],
            "QQQ": [100, 120, 96],
            "IEF": [100, 100, 100],
            "TLT": [100, 100, 100],
        }
    )


class InstitutionalDesk(unittest.TestCase):
    def test_capture_reads_rate_levels_but_adjusted_etf_prices(self):
        from examples import institutional_desk as desk

        raw = pd.DataFrame(
            {
                ("Close", "^TNX"): [4, 4.1],
                ("Adj Close", "^TNX"): [99, 99],
                ("Close", "SPY"): [210, 208],
                ("Adj Close", "SPY"): [200, 201],
            },
            index=pd.to_datetime(["2024-10-01", "2024-10-02"]),
        )
        with patch.object(desk.yf, "download", return_value=raw) as fetch:
            frame = desk.capture(("^TNX", "SPY"))
        self.assertFalse(fetch.call_args.kwargs["auto_adjust"])
        self.assertEqual(frame.iloc[-1].tolist(), ["2024-10-02", 4.1, 201])

    def test_unfunded_spending_is_not_negative_wealth_or_a_paid_check(self):
        tape = market().assign(SPY=[100.0, 0.25, 0.25])
        row = run(193, tape).iloc[0]
        self.assertAlmostEqual(row["Fixed draw USD"], 0.25)
        self.assertAlmostEqual(row["Fixed unpaid USD"], 0.75)
        self.assertAlmostEqual(row["Fixed balance USD"], 0)

    def test_curve_units_and_nonuniform_maturities(self):
        tape = market()
        self.assertAlmostEqual(run(166, tape)["10Y change bp"].iloc[0], 20)
        self.assertAlmostEqual(run(167, tape)["30Y minus 5Y bp"].iloc[1], 50)
        self.assertAlmostEqual(run(168, tape)["Belly residual bp"].iloc[1], 0)
        self.assertEqual(run(169, tape)["Shape"].iloc[0], "Steepening")
        np.testing.assert_allclose(run(170, tape)["Residual sum bp"], 0, atol=1e-12)

    def test_bonds_at_par_and_local_risk_against_full_repricing(self):
        tape = market()
        self.assertAlmostEqual(run(171, tape)["PV USD"].iloc[0], 100 / 1.04**10)
        self.assertAlmostEqual(run(172, tape)["Price USD"].iloc[0], 100)
        self.assertLess(run(173, tape)["Modified duration years"].iloc[0], 10)
        row = run(174, tape).iloc[0]
        self.assertLess(abs(row["Quadratic error USD"]), abs(row["Linear error USD"]))
        self.assertAlmostEqual(run(175, tape)["Holding return %"].iloc[0], 4)

    def test_matching_pv_is_not_matching_dollar_duration(self):
        tape = market()
        pv = 40 / 1.04**5 + 80 / 1.04**10
        self.assertAlmostEqual(run(176, tape)["Liability PV USD"].iloc[0], pv)
        self.assertAlmostEqual(run(177, tape)["Funded %"].iloc[0], 10000 / pv)
        self.assertLess(run(178, tape)["Asset minus liability DV01 USD"].iloc[0], 0)
        row = run(179, tape).iloc[0]
        self.assertAlmostEqual(row["Short sleeve USD"] + row["Long sleeve USD"], pv)
        self.assertAlmostEqual(row["DV01 gap USD"], 0)
        self.assertNotAlmostEqual(run(180, tape)["After twist surplus USD"].iloc[0], 0)

    def test_benchmark_and_linked_attribution(self):
        tape = market()
        # Manager: 70% QQQ + 30% TLT; policy: 60% SPY + 40% IEF, reset daily.
        self.assertAlmostEqual(run(181, tape)["Active pp"].iloc[0], 8)
        self.assertAlmostEqual(run(182, tape)["Capture %"].iloc[0], 100 * 0.14 / 0.06)
        self.assertAlmostEqual(run(183, tape)["Win rate %"].iloc[0], 50)
        risk = run(184, tape)
        self.assertAlmostEqual(risk["Total tracking variance"].iloc[0], 800**2 * 2)
        self.assertAlmostEqual(risk["Variance contribution"].sum(), 800**2 * 2)
        gap = (1.14 * 0.86 - 1.06 * 0.94) * 100
        self.assertAlmostEqual(run(185, tape)["Wealth gap USD"].iloc[-1], gap)
        self.assertAlmostEqual(run(186, tape)["Allocation pp"].sum() / 2, 0)
        self.assertAlmostEqual(run(187, tape)["Selection pp"].iloc[0], 6)
        self.assertAlmostEqual(run(188, tape)["Interaction pp"].iloc[0], 1)
        np.testing.assert_allclose(run(189, tape)["Residual pp"], 0, atol=1e-12)
        rows = run(190, tape)
        self.assertAlmostEqual(rows["Linked gap pp"].sum(), gap)

    def test_spending_changes_the_path_not_the_etf_returns(self):
        tape = market()
        self.assertLess(
            run(191, tape)["Start draw balance USD"].iloc[0],
            run(191, tape)["End draw balance USD"].iloc[0],
        )
        self.assertNotAlmostEqual(
            run(192, tape)["Forward USD"].iloc[-1],
            run(192, tape)["Reversed USD"].iloc[-1],
        )
        self.assertNotAlmostEqual(
            run(193, tape)["Fixed draw USD"].iloc[-1],
            run(193, tape)["Fractional draw USD"].iloc[-1],
        )
        self.assertEqual(run(194, tape)["Cash reserve USD"].iloc[0], 9)
        tape.loc[1, "SPY"] = 50
        self.assertEqual(run(195, tape)["Authorized draw USD"].tolist(), [1, 0.5])

    def test_funding_memo_and_shocks_reconcile(self):
        tape = market()
        self.assertAlmostEqual(
            run(196, tape)["Risk sleeve USD"].iloc[0], 100 - 40 / 1.04**5
        )
        pv = 80 / 1.04**10
        free = 100 - 40 / 1.04**5
        self.assertAlmostEqual(
            run(197, tape)["Required annual %"].iloc[0], 100 * ((80 / free) ** 0.1 - 1)
        )
        row = run(198, tape).iloc[0]
        self.assertAlmostEqual(
            row["Surplus change USD"],
            row["Asset change USD"] - row["Liability change USD"],
        )
        self.assertAlmostEqual(
            run(199, tape)["Top-up USD"].iloc[0], max(0, 1.10 * (100 - free + pv) - 100)
        )
        row = run(200, tape).iloc[0]
        self.assertAlmostEqual(
            row["Cash call USD"],
            max(0, row["Stressed liability USD"] - row["Stressed assets USD"]),
        )

    def test_invalid_observations_are_not_carried_through_a_gap(self):
        for n, field in [(166, "^TNX"), (181, "QQQ"), (200, "SPY")]:
            tape = market()
            tape.loc[1, field] = np.nan
            with self.subTest(n=n), self.assertRaises(ValueError):
                run(n, tape)

    def test_flat_policy_is_not_a_capture_denominator(self):
        # 60% of +6% and 40% of -9% cancel despite binary roundoff.
        tape = market().iloc[:2].assign(SPY=[100.0, 106.0], IEF=[100, 91])
        groups = run(182, tape).set_index("Regime")
        self.assertEqual(groups["Dates"].to_dict(), {"Up": 0, "Down": 0, "Flat": 1})
        self.assertTrue(groups["Capture %"].isna().all())
        self.assertAlmostEqual(groups.loc["Flat", "Manager mean %"], 14)
        # A small but genuine positive policy return must not be classified as flat.
        tape.loc[1, "SPY"] += 0.000001
        positive = run(182, tape).set_index("Regime").loc["Up"]
        self.assertEqual(positive["Dates"], 1)
        self.assertTrue(np.isfinite(positive["Capture %"]))

    def test_equal_books_are_ties_even_when_weighted_sums_round_differently(self):
        tape = market().assign(
            **{s: [100, 57, 100] for s in ("SPY", "QQQ", "TLT", "IEF")}
        )
        row = run(183, tape).iloc[0]
        self.assertEqual(row["Win rate %"], 0)
        self.assertEqual((row.Wins, row.Losses, row.Ties), (0, 0, 2))
        self.assertEqual(row["Mean active pp"], 0)

    def test_unspanned_hedge_is_identified_without_losing_the_liability_mark(self):
        tape = market()
        # 30 / 6.24 and 5 / 1.04 represent the same modified duration.
        tape.loc[1, "^FVX"] = 4
        tape.loc[1, "^TYX"] = 524 + 1e-12
        for number, field in [
            (179, "Long sleeve USD"),
            (180, "After twist surplus USD"),
        ]:
            book = run(number, tape)
            self.assertEqual(
                book["Hedge status"].tolist(),
                ["Matched", "Indistinguishable durations", "Matched"],
            )
            self.assertTrue(pd.isna(book.loc[1, field]))
        self.assertGreater(book.loc[1, "Liability change USD"], 0)

    def test_underfunded_near_payment_cannot_finance_a_negative_risk_sleeve(self):
        tape = market().assign(**{"^FVX": [0, -20, 4]})
        reserve, hurdle = run(196, tape), run(197, tape)
        cost = 40 / 0.8**5
        self.assertAlmostEqual(reserve.loc[1, "Reserve shortfall USD"], cost - 100)
        self.assertAlmostEqual(reserve.loc[1, "Reserved payment USD"], 100 * 0.8**5)
        np.testing.assert_allclose(
            reserve["Reserve invested USD"] + reserve["Risk sleeve USD"], 100
        )
        np.testing.assert_allclose(hurdle["Available USD"], reserve["Risk sleeve USD"])
        self.assertEqual(hurdle.loc[1, "Available USD"], 0)
        self.assertTrue(pd.isna(hurdle.loc[1, "Required annual %"]))
        self.assertAlmostEqual(
            hurdle.loc[0, "Required annual %"], 100 * ((80 / 60) ** 0.1 - 1)
        )

    def test_dollar_thresholds_do_not_turn_roundoff_into_a_cut_or_a_call(self):
        book = run(195, market().assign(SPY=[5, 4.55, 4.55]))
        self.assertEqual(book["Authorized draw USD"].tolist(), [1, 1])
        tape = market().assign(
            SPY=[100, 40.07, 40.06],
            TLT=[100, 239.92, 239.92],
            **{"^FVX": 0.5, "^TNX": 0.5},
        )
        # Both stressed rates are zero. Exactly 120 in assets covers 40 + 80.
        stress = run(200, tape)
        self.assertEqual(stress.loc[1, "Memo"], "Covered in scenario")
        self.assertEqual(stress.loc[1, "Cash call USD"], 0)
        self.assertAlmostEqual(stress.loc[2, "Cash call USD"], 0.0048)

    def test_terminal_and_runway_reports_use_the_whole_ledger(self):
        from examples import institutional_desk as desk
        from examples.practice_data import practice_frame

        tape = practice_frame(190)
        counts, totals = desk.linked_report(run(190, tape))
        self.assertEqual(counts["Return intervals"], len(tape) - 1)
        self.assertAlmostEqual(
            totals["Linked gap pp"].iat[0], run(185, tape)["Wealth gap USD"].iat[-1]
        )
        ledger = run(194, practice_frame(194))
        for length in (8, len(ledger)):
            counts, preview = desk.runway_report(ledger.iloc[:length])
            self.assertEqual(
                counts["Checks requiring an equity sale"], max(0, length - 10)
            )
            if length > 10:
                self.assertEqual(preview.loc[9:10, "Equity sold USD"].tolist(), [0, 1])
