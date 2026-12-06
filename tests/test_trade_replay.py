"""The cited prices are observations; signals, fills and account balances are simulations."""

import json
import unittest

import numpy as np
import pandas as pd
import strategy_replay as sr
import trade_replay as tr
from lab_ids import new_id
from test_course import EXAMPLES, ROOT, load, original_example


def saved(path):
    snapshot = json.loads((ROOT / "samples" / (path.stem + ".json")).read_text())
    return (
        pd.DataFrame(snapshot["rows"], columns=snapshot["columns"]),
        snapshot["captured_utc"],
    )


class TradeReplay(unittest.TestCase):
    def test_adverse_execution_can_miss_a_limit_and_fees_use_stressed_marks(self):
        lab = load(next(EXAMPLES.glob("161_*.py")))
        day = pd.DataFrame(
            {
                "Signal close USD": [100.0, 100.0],
                "Open USD": [101.95, 101.94],
                "Close USD": [105.0, 105.0],
            }
        )
        stressed = lab.adverse_marks(day, 5)
        self.assertEqual(stressed["Signal close USD"].tolist(), [100.0, 100.0])
        self.assertEqual(stressed["Open USD"].tolist(), [102.01, 102.00])
        self.assertEqual(stressed["Close USD"].tolist(), [104.94, 104.94])
        out = tr.account(stressed, [1.0, 1.0])
        self.assertEqual(out["Limit USD"].tolist(), [102.0, 102.0])
        self.assertEqual(out["Requested"].tolist(), [97, 97])
        self.assertEqual(out["Shares"].tolist(), [0, 97])
        self.assertEqual(out.at[0, "Equity USD"], tr.START_USD)
        self.assertAlmostEqual(out.at[1, "Costs USD"], 97 * (102 + 104.94) * 0.0005)
        self.assertAlmostEqual(out.at[1, "Gross USD"], 97 * (104.94 - 102))

    def test_slippage_audit_can_reward_relative_performance_as_absolute_pnl_turns_negative(
        self,
    ):
        path = next(EXAMPLES.glob("161_*.py"))
        lab = load(path)
        frame, _ = saved(path)
        audit = lab.slippage_audit(frame).set_index("Slippage bp/side")
        default = lab.explore(frame)
        for key, col in (
            ("Strategy net %", "Equity USD"),
            ("Daily-entry net %", "Benchmark USD"),
        ):
            self.assertEqual(
                audit.at[0, key], 100 * (default[col].iloc[-1] / tr.START_USD - 1)
            )
        self.assertTrue(audit["Fee bp/side"].eq(tr.FEE_BP).all())
        self.assertEqual(audit["Strategy fills"].tolist(), [35] * 4)
        self.assertEqual(audit["Daily-entry fills"].tolist(), [247, 247, 247, 246])
        self.assertAlmostEqual(audit.at[15, "Strategy net %"], -1.9689701, places=6)
        self.assertGreater(
            audit.at[15, "Excess vs daily entry pp"],
            audit.at[0, "Excess vs daily entry pp"],
        )

    def test_all_fixed_strategy_labs_enforce_an_independent_calendar_when_supplied(
        self,
    ):
        from practice_data import practice_frame

        for number in range(136, 151):
            with self.subTest(lab=number):
                explore = load(original_example(number)).explore
                complete = (
                    practice_frame(new_id(number))
                    .sort_values("Date")
                    .reset_index(drop=True)
                )
                schedule = complete.Date.tolist()
                removed = schedule[len(schedule) // 2]
                gap = complete.loc[complete.Date.ne(removed)]
                pd.testing.assert_frame_equal(
                    explore(complete), explore(complete, expected_sessions=schedule)
                )
                with self.assertRaisesRegex(ValueError, "missing: " + removed):
                    explore(gap, expected_sessions=schedule)
                with self.assertRaisesRegex(ValueError, "unexpected: " + schedule[0]):
                    explore(complete, expected_sessions=schedule[1:])

    def test_rolling_fit_checks_classes_after_slicing_history(self):
        module = load(next(EXAMPLES.glob("157_*.py")))
        inputs = pd.DataFrame(
            np.arange(253 * len(tr.X), dtype=float).reshape(253, -1), columns=tr.X
        )
        fit = inputs.assign(**{tr.Y: tr.HURDLE})
        fit.loc[0, tr.Y] += 1
        # The only winner is present in the earlier window, then rolls out.
        earlier, _ = module.decide(fit.iloc[:-1], inputs.tail(1))
        self.assertTrue(((0 < earlier) & (earlier < 1)).all())
        with self.assertRaisesRegex(ValueError, "0 clear fees, 252 do not"):
            module.decide(fit, inputs.tail(1))

    def test_price_derived_exact_fee_break_even_does_not_create_a_training_class(self):
        module = load(next(EXAMPLES.glob("157_*.py")))
        bars = pd.DataFrame(
            {
                "Date": pd.bdate_range("2023-01-03", periods=273).strftime("%Y-%m-%d"),
                "Ticker": "TEST",
                "Open": 19.99,
                "High": 20.03,
                "Low": 19.98,
                "Close": 20.00,
                "Adj Close": 20.00,
                "Volume": 1000,
            }
        )
        # On the exact tie, (2001 * 9995) == (1999 * 10005) in integer cents.
        for last_close in (20.00, 20.01, 20.02):
            with self.subTest(last_close=last_close):
                bars.loc[bars.index[-1], "Close"] = last_close
                train = tr.panel(bars)
                self.assertEqual(len(train), 252)
                if last_close <= 20.01:
                    with self.assertRaisesRegex(ValueError, "0 clear fees, 252 do not"):
                        module.decide(train, train[tr.X].tail(1))
                else:
                    probability, _ = module.decide(train, train[tr.X].tail(1))
                    self.assertTrue(((0 < probability) & (probability < 1)).all())

    def test_neighbor_vote_uses_the_same_strict_fee_labels_as_logistic(self):
        module = load(next(EXAMPLES.glob("142_*.py")))
        bars = pd.DataFrame(
            {
                "Date": pd.bdate_range("2023-01-03", periods=56).strftime("%Y-%m-%d"),
                "Ticker": "TEST",
                "Open": 19.99,
                "High": 20.03,
                "Low": 19.98,
                "Close": 20.00,
                "Adj Close": 20.00,
                "Volume": 1000,
            }
        )
        for close, expected in [(20.00, 0.0), (20.01, 0.0), (20.02, 1 / 35)]:
            bars.loc[bars.index[-1], "Close"] = close
            train = tr.panel(bars)
            self.assertEqual(len(train), 35)
            vote, _ = module.decide(train, train[tr.X].tail(1), weights="uniform")
            self.assertAlmostEqual(vote.item(), expected)

    def test_logistic_fit_does_not_turn_missing_or_infinite_returns_into_labels(self):
        inputs = pd.DataFrame(1, index=range(3), columns=tr.X)
        for invalid in (np.inf, -np.inf, pd.NA):
            with self.subTest(invalid=invalid):
                fit = inputs.copy()
                fit[tr.Y] = pd.array([0, tr.HURDLE + 1, invalid], dtype="Float64")
                with self.assertRaisesRegex(ValueError, "finite training returns"):
                    tr.classifier(fit, inputs)
        with self.assertRaisesRegex(ValueError, "3 clear fees, 0 do not"):
            tr.classifier(inputs.assign(**{tr.Y: tr.HURDLE + 1}), inputs)

    def test_trend_account_can_beat_daily_entry_but_lose_to_cash(self):
        module = load(next(EXAMPLES.glob("130_*.py")))
        audit = module.benchmark_case().set_index("Book")
        self.assertEqual(audit.Signals.tolist(), [2, 3, 0])
        self.assertEqual(audit.Requests.tolist(), [2, 3, 0])
        self.assertEqual(audit.Fills.tolist(), [1, 2, 0])
        np.testing.assert_allclose(
            audit["Ending equity USD"], [9893.3485, 8924.2285, 10_000]
        )
        self.assertLess(audit.loc["Rule", "Net return %"], 0)
        self.assertAlmostEqual(audit.loc["Rule", "Excess over daily entry pp"], 9.6912)

    def test_branch_counterfactual_restarts_cash_instead_of_subtracting_subtotal(self):
        module = load(next(EXAMPLES.glob("176_*.py")))
        tickets, summary = module.branch_case()
        self.assertEqual(tickets["Combined shares"].tolist(), [97, 107])
        self.assertEqual(tickets["Breakout-only shares"].tolist(), [0, 97])
        np.testing.assert_allclose(tickets["Combined net USD"], [959.815, -1080.165])
        self.assertAlmostEqual(summary["Combined ending USD"], 9879.650)
        self.assertAlmostEqual(summary["Combined less booked reversion USD"], 8919.835)
        self.assertAlmostEqual(summary["Breakout-only ending USD"], 9020.785)
        self.assertAlmostEqual(summary["Replay less subtraction USD"], 100.950)

    def test_channel_breakout_uses_prior_high_and_requires_strict_closing_confirmation(
        self,
    ):
        module = load(next(EXAMPLES.glob("172_*.py")))
        case = module.channel_case()
        self.assertEqual(case["Prior ceiling USD"].tolist(), [100] * 3)
        self.assertEqual(case["Inclusive ceiling USD"].tolist(), [105] * 3)
        self.assertEqual(case["Prior-only rule"].tolist(), ["Cash", "Cash", "Enter"])
        self.assertFalse(case["Inclusive strict pass"].any())
        complete = pd.DataFrame({"High": [100] * 20, "Close": [99] * 20})
        self.assertTrue(module.decide(complete)["Rule state"].eq("Unavailable").all())

    def test_nested_momentum_can_pass_with_a_losing_disjoint_early_segment(self):
        module = load(next(EXAMPLES.glob("175_*.py")))
        audit = module.horizon_case()
        np.testing.assert_allclose(
            audit["Earlier 42-session return %"], [-10, -20, -20]
        )
        np.testing.assert_allclose(audit[module.SCORE], [20, 20, 25])
        np.testing.assert_allclose(audit["63-session return %"], [8, -4, 0])
        self.assertEqual(audit["Rule state"].tolist(), ["Enter", "Cash", "Cash"])

    def test_narrow_range_confirmation_does_not_credit_pre_entry_move(self):
        module = load(next(EXAMPLES.glob("174_*.py")))
        case = module.confirmation_case()
        self.assertEqual(case["Rule state"].tolist(), ["Cash", "Enter"])
        self.assertEqual(case["Setup date"].tolist(), ["2025-01-14"] * 2)
        self.assertEqual(case["Confirmation date"].tolist(), ["2025-01-15"] * 2)
        self.assertEqual(case["Trade date"].tolist(), ["2025-01-16"] * 2)
        self.assertEqual(case["Shares"].tolist(), [0, 95])
        self.assertTrue(np.isnan(case["Filled gross return %"].iloc[0]))
        self.assertAlmostEqual(case["Filled gross return %"].iloc[1], -100 / 105)
        self.assertAlmostEqual(case["Net USD"].iloc[1], -104.9275)

    def test_trend_filter_comparator_shares_eligibility_and_only_removes_trend_gate(
        self,
    ):
        module = load(next(EXAMPLES.glob("170_*.py")))
        warmup = pd.DataFrame({"Adj Close": [100, 100, 100, 97]})
        self.assertEqual(
            module.decide(warmup, trend_filter=False)["Rule state"].tolist(),
            ["Unavailable"] * 4,
        )
        audit = module.trend_filter_case()
        np.testing.assert_allclose(audit[module.SCORE], [-3, -3])
        self.assertGreater(audit["Above SMA200 %"].iloc[0], 0)
        self.assertLess(audit["Above SMA200 %"].iloc[1], 0)
        self.assertEqual(audit["Filtered shares"].tolist(), [101, 0])
        self.assertEqual(audit["Unfiltered shares"].tolist(), [101, 101])
        np.testing.assert_allclose(audit["Filtered net USD"], [192.102, 0])
        np.testing.assert_allclose(audit["Unfiltered net USD"], [192.102, 192.102])

    def test_failed_breakdown_separates_breach_reclaim_and_execution(self):
        module = load(next(EXAMPLES.glob("169_*.py")))
        table = module.reclaim_case()
        self.assertEqual(table["Prior floor USD"].tolist(), [100] * 4)
        self.assertEqual(table[module.SCORE].tolist(), [0, 2, 2, 2])
        self.assertEqual(table["Reclaim USD"].tolist(), [1, -1, 0, 0])
        self.assertEqual(
            table["Rule state"].tolist(), ["Cash", "Cash", "Enter", "Enter"]
        )
        self.assertEqual(table["Requested"].tolist(), [0, 0, 97, 97])
        self.assertEqual(table["Shares"].tolist(), [0, 0, 97, 0])

    def test_prior_zscore_can_qualify_when_inclusive_window_does_not(self):
        module = load(next(EXAMPLES.glob("162_*.py")))
        audit = module.window_case()
        np.testing.assert_allclose(audit["Mean USD"], [100, 99.945])
        np.testing.assert_allclose(audit["Sample SD USD"], [2.051956704, 2.121934321])
        np.testing.assert_allclose(audit[module.SCORE], [-1.510753123, -1.435011428])
        self.assertEqual(audit["Signal"].tolist(), ["Enter", "Cash"])

    def test_lower_band_can_reenter_at_an_unchanged_close(self):
        module = load(next(EXAMPLES.glob("165_*.py")))
        rows = module.flat_case()
        self.assertEqual(rows["Close USD"].tolist(), [97] * 4)
        self.assertEqual(rows["Close change USD"].tolist(), [-3, 0, 0, 0])
        np.testing.assert_allclose(
            rows["Lower band USD"].iloc[-2:], [97.351914709, 96.937651955]
        )
        self.assertEqual(rows["Band rule"].tolist(), ["Cash", "Cash", "Cash", "Enter"])
        self.assertFalse(rows["Band and higher close"].any())

    def test_gap_recovery_includes_price_ties_but_not_one_cent_misses(self):
        module = load(next(EXAMPLES.glob("167_*.py")))
        for prior, opening, close, expected in (
            (11, 10.89, 10.95, "Enter"),  # exactly 1% down
            (11, 10.90, 10.95, "Cash"),  # a cent above the gap threshold
            (10, 8.06, 9.03, "Enter"),  # exactly at the midpoint
            (10, 8.06, 9.02, "Cash"),  # a cent below the midpoint
        ):
            with self.subTest(prior=prior, opening=opening, close=close):
                bars = pd.DataFrame({"Open": [prior, opening], "Close": [prior, close]})
                states = module.decide(bars)["Rule state"].tolist()
                self.assertEqual(states, ["Unavailable", expected])

    def test_gap_recovery_does_not_credit_the_prior_holders_dividend(self):
        module = load(next(EXAMPLES.glob("167_*.py")))
        rows = module.dividend_gap_case()
        np.testing.assert_allclose(rows[module.SCORE], [-2.0, -2.0])
        np.testing.assert_allclose(rows["Prior holder open change %"], [-2.0, 0.0])
        self.assertEqual(rows["Rule state"].tolist(), ["Enter", "Enter"])
        self.assertEqual(rows["Trade date"].tolist(), ["2025-01-08", "2025-01-08"])
        np.testing.assert_allclose(rows["Trade open USD"], [99.50, 99.50])
        np.testing.assert_allclose(rows["Trade close USD"], [99.50, 99.50])
        np.testing.assert_allclose(rows["Strategy dividend USD"], [0.0, 0.0])
        np.testing.assert_allclose(rows["Strategy gross USD"], [0.0, 0.0])
        self.assertLess(rows["Strategy net USD"].iloc[0], 0.0)
        self.assertEqual(rows["Strategy net USD"].nunique(), 1)

    def test_pullback_accepts_an_exact_two_percent_loss_above_sma(self):
        module = load(next(EXAMPLES.glob("170_*.py")))
        for close, state in ((4.90, "Enter"), (4.91, "Cash")):
            with self.subTest(close=close):
                bars = pd.DataFrame({"Adj Close": [4.0] * 196 + [5.0, 5.0, 5.0, close]})
                out = module.decide(bars)["Rule state"]
                self.assertEqual(out.iloc[-2:].tolist(), ["Unavailable", state])

    def test_volume_flush_accepts_exact_loss_and_volume_cutoffs(self):
        module = load(next(EXAMPLES.glob("171_*.py")))
        for close, volume, state in (
            (21.67, 150, "Enter"),
            (21.68, 150, "Cash"),
            (21.67, 149, "Cash"),
        ):
            with self.subTest(close=close, volume=volume):
                bars = pd.DataFrame(
                    {
                        "Adj Close": [22.0] * 20 + [close],
                        "Volume": [100] * 20 + [volume],
                    }
                )
                out = module.decide(bars)["Rule state"]
                self.assertEqual(out.iloc[-2:].tolist(), ["Unavailable", state])

    def test_narrow_range_counts_equal_cent_widths_without_relaxing_confirmation(self):
        module = load(next(EXAMPLES.glob("174_*.py")))
        for prior_high, close, state in (
            (100.51, 101, "Enter"),
            (100.52, 101, "Cash"),
            (100.51, 100.51, "Cash"),
        ):
            with self.subTest(prior_high=prior_high, close=close):
                bars = pd.DataFrame(
                    {
                        "High": [102] * 5 + [100.52, prior_high, 102],
                        "Low": [100] * 5 + [100.01, 100, 100],
                        "Close": [100.2] * 7 + [close],
                    }
                )
                out = module.decide(bars)["Rule state"]
                self.assertEqual(out.iloc[-2:].tolist(), ["Unavailable", state])

    def test_first_confirmed_streak_distinguishes_warmup_and_overlapping_entries(self):
        module = load(next(EXAMPLES.glob("164_*.py")))
        tape = pd.DataFrame({"Adj Close": [100, 99, 98, 97, 96]})
        self.assertEqual(
            module.decide(tape)["Rule state"].tolist(),
            ["Unavailable"] * 3 + ["Enter", "Enter"],
        )
        self.assertEqual(
            module.decide(tape, first_only=True)["Rule state"].tolist(),
            ["Unavailable"] * 4 + ["Cash"],
        )
        audit = module.streak_case()
        self.assertEqual(audit["Every window"].tolist(), ["Enter", "Enter"])
        self.assertEqual(audit["First window"].tolist(), ["Enter", "Cash"])
        self.assertEqual(audit["First shares"].iloc[0], audit["Every shares"].iloc[0])
        self.assertEqual(audit["First shares"].iloc[1], 0)
        self.assertGreater(audit["Every shares"].iloc[1], 0)
        self.assertGreater(audit["Every net USD"].iloc[1], 0)

    def test_fixed_rule_schedule_refuses_to_roll_a_missing_auction(self):
        module = load(next(EXAMPLES.glob("172_*.py")))
        frame, expected = module.auction_fixture()
        self.assertNotIn("2025-06-19", expected)  # Juneteenth closure
        self.assertIn("2025-06-20", expected)  # the scheduled next auction
        pd.testing.assert_frame_equal(
            module.explore(frame), module.explore(frame, expected_sessions=expected)
        )
        missing = frame.loc[frame.Date.ne("2025-06-20")]
        with self.assertRaisesRegex(ValueError, "1 missing: 2025-06-20"):
            sr.replay(missing, self.fail, expected_sessions=expected)
        with self.assertRaisesRegex(ValueError, "1 unexpected: 2025-06-20"):
            sr.replay(
                frame,
                self.fail,
                expected_sessions=[d for d in expected if d != "2025-06-20"],
            )
        rows = module.auction_case()
        self.assertEqual(rows["Intended date"].tolist(), ["2025-06-20"] * 3)
        self.assertEqual(
            rows["Replayed date"].iloc[:2].tolist(), ["2025-06-20", "2025-06-23"]
        )
        self.assertEqual(rows["Shares"].iloc[:2].tolist(), [0, 95])
        np.testing.assert_allclose(rows["Limit USD"].iloc[:2], [105.06, 105.06])
        self.assertAlmostEqual(rows.at[1, "Net USD"], 559.835)
        self.assertTrue(pd.isna(rows.at[2, "Shares"]))
        self.assertIn("1 missing: 2025-06-20", rows.at[2, "Date check"])

    def test_holding_period_schedule_prevents_wrong_training_label_dates(self):
        lesson = load(next(EXAMPLES.glob("125_*.py")))
        prices, expected = lesson.label_date_fixture()
        pd.testing.assert_frame_equal(
            lesson.explore(prices), lesson.explore(prices, expected_sessions=expected)
        )
        rows, refusal = lesson.label_date_case()
        self.assertEqual(rows["Trade date"].tolist(), ["2025-01-07", "2025-01-08"])
        np.testing.assert_allclose(rows["Adjusted overnight bp"], [100, 300])
        np.testing.assert_allclose(rows["Next adjusted bp"], [-100, 400])
        np.testing.assert_allclose(rows["Session bp"], [-198.01980198, 97.08737864])
        self.assertIn("1 missing: 2025-01-07", refusal)
        incomplete = prices.iloc[::2]
        for number in (151, 152, 153):
            with self.subTest(number=number):
                module = load(original_example(number))
                with self.assertRaisesRegex(ValueError, "1 missing: 2025-01-07"):
                    module.explore(incomplete, expected_sessions=expected)
                with self.assertRaisesRegex(ValueError, "1 unexpected: 2025-01-07"):
                    module.explore(prices, expected_sessions=expected[::2])

    def test_independent_session_schedule_refuses_missing_and_unscheduled_bars(self):
        labels = ["2025-01-07", "2025-01-08", "2025-01-09"]
        bars = pd.DataFrame({"Date": labels[::2]})
        tr.require_session_schedule(bars.iloc[::-1], labels[::2])
        with self.assertRaisesRegex(ValueError, r"1 missing: 2025-01-08"):
            tr.replay(bars, self.fail, "Never fits", expected_sessions=labels)
        with self.assertRaisesRegex(ValueError, r"1 unexpected: 2025-01-09"):
            tr.replay(bars, self.fail, "Never fits", expected_sessions=labels[:1])
        with self.assertRaisesRegex(ValueError, "unique observed session dates"):
            tr.require_session_schedule(bars, [labels[0], labels[0], labels[2]])

    def test_rolling_replay_keeps_outputs_when_independent_schedule_matches(self):
        path = next(EXAMPLES.glob("157_*.py"))
        module = load(path)
        frame, _ = saved(path)
        result = module.explore(frame)
        pd.testing.assert_frame_equal(
            result, module.explore(frame, expected_sessions=frame.Date)
        )
        scheduled = frame.Date.tolist()
        with self.assertRaisesRegex(ValueError, scheduled[300]):
            module.explore(frame.drop(index=300), expected_sessions=scheduled)

    def test_next_bar_changes_pnl_not_preopen_order(self):
        path = next(EXAMPLES.glob("161_*.py"))
        frame, _ = saved(path)
        model = load(path)
        original = model.explore(frame)
        fill = original.loc[original.Shares.gt(0)].iloc[0]
        changed = frame.copy()
        i = changed.index[changed.Date == fill["Trade date"]][0]
        changed.loc[i, ["Open", "High", "Low", "Close", "Adj Close"]] *= 1.1
        revised = model.explore(changed)
        preopen = [
            "Signal date",
            "Last fit outcome",
            model.SCORE,
            "Allocation",
            "Requested",
            "Limit USD",
        ]
        pd.testing.assert_frame_equal(
            original.loc[: fill.name, preopen], revised.loc[: fill.name, preopen]
        )
        self.assertEqual(revised.at[fill.name, "Shares"], 0)
        self.assertNotEqual(revised.at[fill.name, "Net USD"], fill["Net USD"])
        self.assertTrue((original["Last fit outcome"] < original["Signal date"]).all())
        self.assertGreater(original["Last fit outcome"].nunique(), 1)
        early, calibration = tr.inner_split(tr.panel(frame))
        self.assertLess(early["Trade date"].max(), calibration.index.min())

    def test_costs_use_both_notionals_and_cash_compounds(self):
        days = pd.DataFrame(
            {
                "Signal close USD": [100, 100, 100],
                "Open USD": [100, 103, 101],
                "Close USD": [110, 120, 90],
            }
        )
        a = tr.account(days, [1, 1, 0.5])
        shares = int(10_000 / (102 * 1.0005))
        after = 10_000 + shares * (10 - (100 + 110) * 0.0005)
        last_shares = int(after * 0.5 / (102 * 1.0005))
        self.assertEqual(a.Shares.tolist(), [shares, 0, last_shares])
        self.assertGreater(a.Requested.iloc[1], 0)
        self.assertAlmostEqual(a["Equity USD"].iloc[1], after)
        self.assertAlmostEqual(
            a["Equity USD"].iloc[2], after + last_shares * (-11 - 191 * 0.0005)
        )
        self.assertAlmostEqual((1 + tr.HURDLE / 10000) * (1 - 0.0005), 1 + 0.0005)

    def test_today_sizing_uses_exact_cash_from_prior_fill(self):
        days = pd.DataFrame(
            {
                "Signal close USD": [17.15, 9.81],
                "Open USD": [17.49, 10.00],
                "Close USD": [22.51, 10.00],
            }
        )
        # The first round trip earns exactly USD 5 after both fees.
        # That makes USD 10,005 exactly enough for 1000 shares tomorrow.
        path = tr.account(days, [0.002, 1], fee_bp=5, comparison_fee_bp=15)
        self.assertEqual(path.at[0, "Equity USD"], 10005)
        self.assertEqual(path["Shares"].tolist(), [1, 1000])
        self.assertEqual(path["Comparison fee shares"].tolist(), [1, 999])

    def test_whole_share_fee_inclusive_cash_boundary(self):
        days = pd.DataFrame(
            {
                "Signal close USD": [10.03],
                "Open USD": [10.23],
                "Close USD": [11.0],
            }
        )
        at_cost = tr.account(days, [0.0010235115], fee_bp=5, comparison_fee_bp=5)
        self.assertEqual(
            at_cost.loc[0, ["Requested", "Shares", "Comparison fee shares"]].tolist(),
            [1, 1, 1],
        )
        self.assertAlmostEqual(at_cost.at[0, "Net USD"], 0.759385)
        below = tr.account(days, [0.0010225115], fee_bp=5, comparison_fee_bp=5)
        self.assertEqual(
            below.loc[0, ["Requested", "Shares", "Comparison fee shares"]].tolist(),
            [0, 0, 0],
        )
        higher_fee = tr.account(days, [0.0010235115], fee_bp=5, comparison_fee_bp=15)
        self.assertEqual(higher_fee.at[0, "Shares"], 1)
        self.assertEqual(higher_fee.at[0, "Comparison fee shares"], 0)
        above_limit = tr.account(
            days.assign(**{"Open USD": 10.24}),
            [0.0010235115],
            fee_bp=5,
            comparison_fee_bp=5,
        )
        self.assertEqual(
            above_limit.loc[
                0, ["Requested", "Shares", "Comparison fee shares"]
            ].tolist(),
            [1, 0, 0],
        )

    def test_incomplete_bar_is_not_silently_skipped(self):
        frame, _ = saved(next(EXAMPLES.glob("138_*.py")))
        frame.loc[100, "Open"] = np.nan
        with self.assertRaisesRegex(ValueError, "complete positive"):
            tr.panel(frame)

    def test_nullable_missing_bar_is_rejected_before_calculating_features_or_labels(
        self,
    ):
        dates = ["2025-01-02", "2025-01-03"]
        frame = pd.DataFrame(
            dict(
                Date=dates,
                Ticker="SPY",
                Open=100.0,
                High=102.0,
                Low=98.0,
                Close=101.0,
                Volume=500.0,
            )
            | {"Adj Close": 100.0}
        )
        typed = frame.astype(dict.fromkeys(tr.FIELDS, "Float64"))
        self.assertEqual(tr.checked_bars(typed).index.tolist(), dates)
        for field in tr.FIELDS:
            invalid = typed.copy()
            invalid.at[0, field] = pd.NA
            with (
                self.subTest(field=field),
                self.assertRaisesRegex(ValueError, "complete positive"),
            ):
                tr.panel(invalid)

    def test_nullable_execution_prices_are_rejected_even_when_no_order_is_requested(
        self,
    ):
        days = pd.DataFrame(
            {"Signal close USD": [100.0], "Open USD": [101.0], "Close USD": [102.0]},
            dtype="Float64",
        )
        self.assertEqual(tr.account(days, [0]).at[0, "Equity USD"], tr.START_USD)
        for field in days:
            invalid = days.copy()
            invalid.at[0, field] = pd.NA
            with (
                self.subTest(field=field),
                self.assertRaisesRegex(
                    ValueError, "finite positive signal and execution prices"
                ),
            ):
                tr.account(invalid, [0])

    def test_exported_ledgers_reconcile_to_source_bars_and_summary(self):
        for group, ids in [("ml", range(112, 136)), ("strategy", range(136, 151))]:
            self.check_ledgers(group, ids)

    def check_ledgers(self, group, ids):
        summary = pd.read_csv(ROOT / f"assets/{group}_trading_summary.csv").set_index(
            "Lab"
        )
        self.assertEqual(summary.index.tolist(), [new_id(n) for n in ids])
        for n, s in summary.iterrows():
            path = next(EXAMPLES.glob(f"{n}_*.py"))
            with self.subTest(lesson=path.stem):
                frame, stamp = saved(path)
                bars = frame.set_index("Date")
                actual = bars.loc["2025-01-01":"2025-12-31"]
                day = pd.read_csv(
                    ROOT / f"assets/{group}_ledgers" / (path.stem + ".csv")
                )
                self.assertEqual(day["Trade date"].tolist(), actual.index.tolist())
                self.assertEqual(
                    day["Signal date"].tolist(),
                    bars.index.to_series().shift().loc[actual.index].tolist(),
                )
                if group == "ml":
                    self.assertTrue(
                        (day["Last fit outcome"] < day["Signal date"]).all()
                    )
                else:
                    np.testing.assert_array_equal(
                        day.Allocation, day["Rule state"].eq("Enter")
                    )
                self.assertTrue(day.Allocation.between(0, 1).all())
                self.assertTrue(
                    day.Ticker.eq(s.Ticker).all()
                    and day["Captured UTC"].eq(stamp).all()
                )
                np.testing.assert_allclose(
                    day[["Open USD", "Close USD"]], actual[["Open", "Close"]]
                )
                opening, close = actual.Open.to_numpy(), actual.Close.to_numpy()
                prior = day["Equity USD"].shift(fill_value=tr.START_USD)
                self.assertTrue(
                    (
                        day.Requested * day["Limit USD"] * 1.0005
                        <= prior * day.Allocation + 1e-8
                    ).all()
                )
                np.testing.assert_array_equal(
                    day.Shares, np.where(opening <= day["Limit USD"], day.Requested, 0)
                )
                net = day.Shares * ((close - opening) - 0.0005 * (close + opening))
                np.testing.assert_allclose(
                    day["Equity USD"], tr.START_USD + net.cumsum()
                )
                self.assertAlmostEqual(s["Net USD"], net.sum())
                self.assertEqual(s["Filled round trips"], (day.Shares > 0).sum())
                self.assertAlmostEqual(
                    s["Benchmark ending USD"], day["Benchmark USD"].iloc[-1]
                )
                self.assertAlmostEqual(
                    s["Net return %"], 100 * net.sum() / tr.START_USD
                )
                benchmark_net = day["Benchmark USD"].iloc[-1] - tr.START_USD
                self.assertAlmostEqual(
                    s["Excess vs daily entry pp"],
                    100 * (net.sum() - benchmark_net) / tr.START_USD,
                )
                self.assertAlmostEqual(
                    s["Sessions invested %"], 100 * (day.Shares > 0).mean()
                )
                if n == 135:
                    stress = tr.account(day, day.Allocation, fee_bp=15)
                    np.testing.assert_allclose(
                        day["Stress equity USD"], stress["Equity USD"]
                    )
