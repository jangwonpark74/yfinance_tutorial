"""Hand-priced tickets and time-boundary checks; no provider request is needed."""

import unittest
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pandas as pd
from test_course import EXAMPLES, load, original_example

from examples.practice_data import practice_frame


def lesson(n):
    return load(original_example(n))


def chain():
    # Asymmetric wings: three dollars wide below spot, two above.
    rows = [
        ("put", 95, 0.85, 1.05, 0.30),
        ("put", 98, 1.60, 1.85, 0.26),
        ("put", 100, 1.80, 2.0, 0.24),
        ("call", 100, 1.90, 2.10, 0.20),
        ("call", 102, 1.40, 1.50, 0.18),
        ("call", 104, 0.70, 0.80, 0.17),
    ]
    return pd.DataFrame(
        rows, columns=["Side", "strike", "bid", "ask", "impliedVolatility"]
    ).assign(
        Ticker="SPY",
        Spot=100.0,
        Expiry="2025-03-21",
        **{"Chain date": "2025-02-21", "Spot time UTC": "2025-02-21T18:15:00+00:00"},
    )


class OptionStrategyLabs(unittest.TestCase):
    def test_condor_expiry_assignment_can_leave_stock_without_a_long_put(self):
        ledger, intact = lesson(164).pin_case()
        assigned = ledger.loc[ledger.Path.eq("Short put assigned")]
        self.assertEqual(assigned["Shares after event"].tolist(), [0, 100, 0])
        np.testing.assert_allclose(
            assigned["Economic cash flow USD"], [112.40, -9800, 9000]
        )
        self.assertAlmostEqual(assigned["Cumulative flow USD"].iloc[-1], -687.60)
        no_assignment = ledger.loc[ledger.Path.eq("No assignment")]
        self.assertEqual(no_assignment["Shares after event"].tolist(), [0, 0])
        self.assertAlmostEqual(no_assignment["Cumulative flow USD"].iloc[-1], 112.40)
        np.testing.assert_allclose(intact["Intact package P/L USD"], [112.40, -187.60])

    def test_collar_assignment_date_changes_dividend_at_the_same_expiry_price(self):
        module = load(next(EXAMPLES.glob("185_*.py")))
        rows = module.assignment_case()
        self.assertEqual(rows["Expiry spot USD"].tolist(), [106, 106])
        self.assertEqual(rows["Delivery strike USD"].tolist(), [105, 105])
        self.assertEqual(rows["Put payoff USD"].tolist(), [0, 0])
        self.assertEqual(rows["Dividend earned USD"].tolist(), [0, 120])
        np.testing.assert_allclose(rows["Economic P/L USD"], [498.70, 618.70])

    def test_independent_calendar_keeps_an_omitted_close_visible_in_rv(self):
        run = lesson(162).explore
        dates = (
            pd.bdate_range(
                end="2025-02-20", periods=22, freq="C", holidays=["2025-02-17"]
            )
            .strftime("%Y-%m-%d")
            .tolist()
        )
        moves = np.array([0.01, -0.01] * 10 + [0.03])
        closes = pd.DataFrame(
            {
                "Date": dates,
                "Close": 100 * np.exp(np.r_[0.0, moves.cumsum()]),
                "Ticker": "SPY",
                "Side": "close",
            }
        )
        tape = pd.concat([chain(), closes], ignore_index=True)
        intact = run(tape, expected_sessions=dates[1:]).set_index("RV window")
        self.assertEqual(intact["Unavailable scheduled closes"].tolist(), [0, 0])
        self.assertEqual(intact["Usable returns"].tolist(), [10, 20])
        omitted = tape.loc[tape.Date.ne(dates[5])]
        observed_only = run(omitted).set_index("RV window")
        self.assertEqual(
            observed_only.at[20, "Usable returns"], 20
        )  # bridges the missing row
        checked = run(omitted, expected_sessions=dates[1:]).set_index("RV window")
        self.assertEqual(checked["Unavailable scheduled closes"].tolist(), [0, 1])
        self.assertEqual(checked["Usable returns"].tolist(), [10, 18])
        self.assertAlmostEqual(
            checked.at[10, "Trailing RV %"], intact.at[10, "Trailing RV %"]
        )
        for field in (
            "Trailing RV %",
            "IV minus RV pp",
            "Down case P/L USD",
            "Up case P/L USD",
        ):
            self.assertTrue(pd.isna(checked.at[20, field]))
        pd.testing.assert_series_equal(checked["ATM IV %"], intact["ATM IV %"])
        pd.testing.assert_series_equal(
            checked["Straddle debit USD"], intact["Straddle debit USD"]
        )
        with self.assertRaisesRegex(ValueError, "unexpected observed close"):
            run(tape, expected_sessions=dates[1:5] + dates[6:])
        with self.assertRaisesRegex(ValueError, "precede"):
            run(tape, expected_sessions=dates + ["2025-02-21"])
        no_closes = run(chain(), expected_sessions=dates[1:]).set_index("RV window")
        self.assertEqual(no_closes["Unavailable scheduled closes"].tolist(), [11, 21])
        self.assertEqual(no_closes["Usable returns"].tolist(), [0, 0])
        self.assertTrue(no_closes["ATM IV %"].eq(22.0).all())

    def test_iv_is_forward_looking_and_rv_uses_only_prior_closes_without_bridging(self):
        run = lesson(162).explore
        dates = pd.bdate_range(
            end="2025-02-20", periods=21, freq="C", holidays=["2025-02-17"]
        )
        returns = np.array([0.01, -0.01] * 5 + [0.02, -0.02] * 5)
        closes = pd.DataFrame(
            {
                "Date": dates.strftime("%Y-%m-%d"),
                "Close": 100 * np.exp(np.r_[0.0, returns.cumsum()]),
                "Ticker": "SPY",
                "Side": "close",
            }
        )
        tape = pd.concat([chain(), closes], ignore_index=True)
        rows = run(tape).set_index("RV window")
        for n in (10, 20):
            rv = np.std(returns[-n:], ddof=1) * np.sqrt(252) * 100
            row = rows.loc[n]
            self.assertEqual(
                (row["RV through"], row["Usable returns"], row["Days to expiry"]),
                ("2025-02-20", n, 28),
            )
            self.assertAlmostEqual(row["ATM IV %"], 22.0)
            self.assertAlmostEqual(row["Trailing RV %"], rv)
            self.assertAlmostEqual(row["IV minus RV pp"], 22 - rv)
            self.assertAlmostEqual(row["Variance gap pt²"], 22**2 - rv**2)
            move = 100 * rv / 100 * np.sqrt(28 / 365)
            self.assertAlmostEqual(row["RV move USD"], move)
            self.assertAlmostEqual(
                row["Down case P/L USD"], 100 * abs((100 - move) - 100) - 411.30
            )
            self.assertAlmostEqual(
                row["Up case P/L USD"], 100 * abs((100 + move) - 100) - 411.30
            )
        later = closes.iloc[:2].assign(
            Date=["2025-02-21", "2025-02-24"], Close=[1.0, 9999.0]
        )
        pd.testing.assert_frame_equal(
            run(tape), run(pd.concat([later, tape]).sample(frac=1, random_state=42))
        )
        tape.loc[tape.Date.eq(dates[2].strftime("%Y-%m-%d")), "Close"] = np.nan
        damaged = run(tape).set_index("RV window")
        self.assertEqual(damaged.at[20, "Usable returns"], 18)
        self.assertTrue(pd.isna(damaged.at[20, "IV minus RV pp"]))
        self.assertAlmostEqual(
            damaged.at[10, "Trailing RV %"], rows.at[10, "Trailing RV %"]
        )
        tape.loc[tape.Side.eq("put") & tape.strike.eq(100), "impliedVolatility"] = 1e-5
        screened = run(tape)
        self.assertTrue(
            screened["ATM IV %"].isna().all()
        )  # never average just the good leg
        self.assertTrue(screened["Call IV %"].eq(20).all())
        self.assertTrue(
            pd.notna(screened.iloc[0]["Up case P/L USD"])
        )  # actual asks still usable
        tape.loc[tape.Side.eq("put") & tape.strike.eq(100), "bid"] = 0.0
        self.assertTrue(
            run(tape)["Up case P/L USD"].isna().all()
        )  # do not buy half a pair

    def test_all_null_input_columns_withhold_only_the_dependent_results(self):
        run = lesson(162).explore
        tape = practice_frame(182)
        baseline = run(tape)
        for field in ("Close", "bid", "ask", "impliedVolatility"):
            with self.subTest(field=field):
                rows = run(tape.assign(**{field: None}))  # JSON null in every cell
                if field == "Close":
                    self.assertTrue(rows["Usable returns"].eq(0).all())
                    self.assertTrue(rows["Trailing RV %"].isna().all())
                    pd.testing.assert_series_equal(
                        rows["ATM IV %"], baseline["ATM IV %"]
                    )
                else:
                    pd.testing.assert_series_equal(
                        rows["Trailing RV %"], baseline["Trailing RV %"]
                    )
                    self.assertTrue(rows["ATM IV %"].isna().all())
                if field == "impliedVolatility":
                    pd.testing.assert_series_equal(
                        rows["Up case P/L USD"], baseline["Up case P/L USD"]
                    )
                else:
                    self.assertTrue(rows["Up case P/L USD"].isna().all())

    def test_unreadable_input_only_withholds_dependent_option_or_rv_values(self):
        run = lesson(162).explore
        tape = practice_frame(182)
        baseline = run(tape)
        atm_put = tape.Side.eq("put") & tape.strike.eq(baseline["Strike USD"].iat[0])
        close = tape.loc[tape.Side.eq("close")].sort_values("Date").index[1]

        bad_iv = run(
            tape.assign(
                impliedVolatility=tape.impliedVolatility.astype(object).mask(
                    atm_put, "unavailable"
                )
            )
        )
        self.assertTrue(bad_iv["ATM IV %"].isna().all())
        for field in ("Trailing RV %", "Straddle debit USD", "Up case P/L USD"):
            pd.testing.assert_series_equal(bad_iv[field], baseline[field])
        bad_bid = run(
            tape.assign(bid=tape.bid.astype(object).mask(atm_put, "unavailable"))
        )
        self.assertTrue(bad_bid["Straddle debit USD"].isna().all())
        pd.testing.assert_series_equal(
            bad_bid["Trailing RV %"], baseline["Trailing RV %"]
        )

        closes = tape.Close.astype(object)
        closes.at[close] = "unavailable"
        bad_close = run(tape.assign(Close=closes)).set_index("RV window")
        self.assertEqual(bad_close.at[20, "Usable returns"], 18)
        self.assertTrue(pd.isna(bad_close.at[20, "Trailing RV %"]))
        self.assertEqual(
            bad_close.at[10, "Trailing RV %"], baseline["Trailing RV %"].iat[0]
        )
        pd.testing.assert_series_equal(
            bad_close["ATM IV %"].reset_index(drop=True), baseline["ATM IV %"]
        )

        # A bad selected leg still cannot produce a straddle ticket.
        with self.assertRaisesRegex(ValueError, "no usable two-sided put quote"):
            lesson(163).explore(
                tape.assign(bid=tape.bid.astype(object).mask(atm_put, "unavailable"))
            )

    def test_boolean_option_fields_are_not_prices_or_implied_volatility(self):
        tape = chain()
        short_put = tape.Side.eq("put") & tape.strike.eq(98)
        invalid = tape.assign(bid=tape.bid.astype(object).mask(short_put, True))
        with self.assertRaisesRegex(ValueError, "no usable two-sided put quote"):
            lesson(164).explore(invalid)
        numeric = tape.assign(bid=tape.bid.astype(object).mask(short_put, "1.60"))
        pd.testing.assert_frame_equal(
            lesson(164).explore(numeric), lesson(164).explore(tape)
        )

        run = lesson(162).explore
        sample = practice_frame(182)
        baseline = run(sample)
        atm_put = sample.Side.eq("put") & sample.strike.eq(
            baseline["Strike USD"].iat[0]
        )
        invalid_iv = sample.impliedVolatility.astype(object).mask(
            atm_put, np.bool_(True)
        )
        audited = run(sample.assign(impliedVolatility=invalid_iv))
        self.assertTrue(audited["ATM IV %"].isna().all())
        for field in ("Trailing RV %", "Straddle debit USD", "Up case P/L USD"):
            pd.testing.assert_series_equal(audited[field], baseline[field])

    def test_straddle_uses_two_asks_and_two_fees_and_never_last_or_mid(self):
        run = lesson(163).explore
        tape = chain()
        rows = run(tape).set_index("Scenario spot USD")
        self.assertAlmostEqual(rows.at[100, "Straddle P/L USD"], -411.30)
        self.assertAlmostEqual(rows.at[110, "Straddle P/L USD"], 588.70)
        self.assertAlmostEqual(rows.at[90, "Straddle P/L USD"], 588.70)
        for root in ("Lower break-even USD", "Upper break-even USD"):
            self.assertAlmostEqual(
                rows.loc[rows.iloc[0][root], "Straddle P/L USD"], 0.0
            )
        tape.loc[tape.Side.eq("call") & tape.strike.eq(100), "ask"] += 1
        self.assertAlmostEqual(
            run(tape).set_index("Scenario spot USD").at[100, "Straddle P/L USD"],
            -511.30,
        )
        for bad_bid, bad_ask in [(0, 2), (3, 2), (1, np.inf), (1, np.nan)]:
            with (
                self.subTest(bid=bad_bid, ask=bad_ask),
                self.assertRaisesRegex(ValueError, "quote"),
            ):
                run(
                    chain().assign(
                        bid=lambda d: d.bid.where(d.strike.ne(100), bad_bid),
                        ask=lambda d: d.ask.where(d.strike.ne(100), bad_ask),
                    )
                )

    def test_straddle_path_only_changes_pnl_if_stock_is_traded(self):
        module = lesson(163)
        ledger = module.hedge_path_case()
        flat = ledger.loc[ledger.Path.eq("Flat")]
        round_trip = ledger.loc[ledger.Path.eq("Rise then return")]
        np.testing.assert_allclose(flat["Option cash flow USD"], [-411.30, 0.0, 0.0])
        np.testing.assert_allclose(
            round_trip["Option cash flow USD"], flat["Option cash flow USD"]
        )
        self.assertEqual(round_trip["Spot USD"].tolist(), [100.0, 110.0, 100.0])
        self.assertEqual(round_trip["Shares traded"].tolist(), [0, -50, 50])
        self.assertEqual(round_trip["Shares held"].tolist(), [0, -50, 0])
        np.testing.assert_allclose(round_trip["Stock fee USD"], [0.0, 0.50, 0.50])
        np.testing.assert_allclose(
            round_trip["Net stock cash flow USD"], [0.0, 5499.50, -5000.50]
        )
        self.assertAlmostEqual(flat["Cumulative flow USD"].iloc[-1], -411.30)
        self.assertAlmostEqual(round_trip["Cumulative flow USD"].iloc[-1], 87.70)
        expiry = module.explore(chain()).set_index("Scenario spot USD")
        self.assertAlmostEqual(expiry.at[100.0, "Straddle P/L USD"], -411.30)

    def test_straddle_zero_boundary_is_not_a_negative_break_even(self):
        run = lesson(163).explore
        tape = chain()
        at_strike = tape.strike.eq(100)
        tape.loc[at_strike & tape.Side.eq("call"), "ask"] = 50.0
        put = at_strike & tape.Side.eq("put")
        for total in (100.0, 110.0):
            # These invented asks include a fee residual so the total is exact.
            tape.loc[put, "ask"] = total - 50.0 - 0.013
            audit = run(tape).set_index("Scenario spot USD")
            self.assertAlmostEqual(
                audit.at[0.0, "Straddle P/L USD"], 100 * (100 - total)
            )
            self.assertAlmostEqual(audit.at[100.0 + total, "Straddle P/L USD"], 0.0)
            self.assertAlmostEqual(audit.at[100.0, "Straddle P/L USD"], -100.0 * total)
            lower = audit.iloc[0]["Lower break-even USD"]
            if total == 100.0:
                self.assertEqual(lower, 0.0)
            else:
                self.assertTrue(pd.isna(lower))
            self.assertTrue((audit.index >= 0.0).all())

    def test_condor_wider_wing_sets_loss_and_noncredit_package_is_rejected(self):
        run = lesson(164).explore
        rows = run(chain()).set_index("Scenario spot USD")
        expected = {
            90: -187.60,
            95: -187.60,
            98: 112.40,
            100: 112.40,
            102: 112.40,
            104: -87.60,
            110: -87.60,
        }
        for end, pnl in expected.items():
            self.assertAlmostEqual(rows.at[end, "Condor P/L USD"], pnl)
        self.assertAlmostEqual(rows.iloc[0]["Max loss USD"], 187.60)
        for root in ("Lower break-even USD", "Upper break-even USD"):
            self.assertAlmostEqual(rows.at[rows.iloc[0][root], "Condor P/L USD"], 0.0)
        with self.assertRaisesRegex(ValueError, "credit"):
            run(chain().assign(ask=lambda d: d.ask.where(d.strike.ne(95), 5.0)))
        with self.assertRaisesRegex(ValueError, "distinct"):
            run(chain().loc[lambda d: d.strike.ne(104)])

    def test_condor_net_credit_can_eliminate_a_unique_upper_crossing(self):
        module = lesson(164)
        audit = module.wing_case().set_index("Net credit/share")
        np.testing.assert_allclose(audit["Put tail P/L USD"], [-190, -100, -60])
        np.testing.assert_allclose(audit["Call tail P/L USD"], [-90, 0, 40])
        np.testing.assert_allclose(audit["Lower break-even USD"], [96.90, 96.0, 95.60])
        self.assertEqual(
            audit["Upper zero P/L"].tolist(), ["103.10", "At or above 104.00", "None"]
        )
        end = np.array([95.60, 102.0, 103.99, 104.0, 110.0])
        high = module.expiry_pnl(end, 95.0, 98.0, 102.0, 104.0, 2.40)
        self.assertAlmostEqual(high[0], 0.0)
        self.assertTrue((high[1:] >= 40 - 1e-10).all())
        exact = module.expiry_pnl(end, 95.0, 98.0, 102.0, 104.0, 2.0)
        self.assertGreater(exact[2], 0.0)
        np.testing.assert_allclose(exact[3:], 0.0)

    def test_collar_preserves_signed_hedge_cost_and_never_uses_iv_as_a_premium(self):
        run = lesson(165).explore
        tape = chain()
        for bid, expected_net_debit in [(1.40, 0.463), (2.50, -0.637)]:
            call = tape.Side.eq("call") & tape.strike.eq(102)
            tape.loc[call, ["bid", "ask"]] = [bid, bid + 0.2]
            rows = run(tape).set_index("Scenario spot USD")
            for end in (90, 100, 110):
                expected = 100 * (min(102, max(98, end)) - 100 - expected_net_debit)
                self.assertAlmostEqual(rows.at[end, "Collar P/L USD"], expected)
                self.assertAlmostEqual(
                    rows.at[end, "Shares P/L USD"], 100 * (end - 100)
                )
                self.assertAlmostEqual(
                    rows.at[end, "Put-only P/L USD"],
                    100 * (max(end, 98) - 100 - 1.85) - 0.65,
                )
            self.assertAlmostEqual(rows.iloc[0]["Put minus call IV pp"], 8.0)
        tape.loc[call, "impliedVolatility"] = np.nan
        changed = run(tape).set_index("Scenario spot USD")
        self.assertTrue(changed["Put minus call IV pp"].isna().all())
        pd.testing.assert_series_equal(
            changed["Collar P/L USD"], rows["Collar P/L USD"]
        )

    def test_collar_put_only_crossover_depends_on_incremental_call_credit(self):
        run = lesson(165).explore
        tape = chain()
        selected = tape.Side.eq("call") & tape.strike.eq(102)
        for bid, relation in (
            (1.4, "One crossing"),
            (0.0065, "Tie through call strike"),
            (0.003, "Put-only always leads"),
        ):
            tape.loc[selected, ["bid", "ask"]] = [bid, 0.2 + bid]
            rows = run(tape).set_index("Scenario spot USD")
            self.assertTrue(rows["Put-only comparison"].eq(relation).all())
            np.testing.assert_allclose(
                rows["Collar less put-only USD"],
                rows["Collar P/L USD"] - rows["Put-only P/L USD"],
                atol=1e-10,
            )
            if bid > 0.0065:
                cross = rows["Equal P/L spot USD"].iloc[0]
                self.assertAlmostEqual(cross, 103.3935)
                self.assertAlmostEqual(rows.at[cross, "Collar less put-only USD"], 0)
                self.assertGreater(rows.at[102, "Collar less put-only USD"], 0)
                self.assertLess(rows.at[110, "Collar less put-only USD"], 0)
            else:
                self.assertTrue(rows["Equal P/L spot USD"].isna().all())
                if bid == 0.0065:
                    self.assertEqual(rows.at[100, "Collar less put-only USD"], 0)
                else:
                    self.assertTrue(rows["Collar less put-only USD"].lt(0).all())

    def test_one_snapshot_only_and_no_search_for_a_cheaper_atm(self):
        run = lesson(163).explore
        tape = chain()
        for bad in [
            pd.concat([tape, tape.iloc[[0]]]),
            tape.assign(Expiry=tape.Expiry.mask(tape.strike.eq(95), "2025-04-18")),
            tape.assign(Ticker=tape.Ticker.mask(tape.strike.eq(95), "QQQ")),
        ]:
            with self.assertRaises(ValueError):
                run(bad)
        # Exactly equidistant listed strikes: choose lower before looking at quotes.
        paired = pd.concat(
            [tape[tape.strike.eq(100)].assign(strike=k) for k in (99, 101)]
        )
        self.assertEqual(run(paired).iloc[0]["Strike USD"], 99.0)
        with self.assertRaisesRegex(ValueError, "quote"):
            run(paired.assign(bid=paired.bid.mask(paired.strike.eq(99), 0)))

    def test_chain_rejects_missing_and_normalized_duplicate_strikes(self):
        import option_desk as desk

        tape = chain()
        missing = tape.assign(strike=tape["strike"].astype("Float64"))
        missing.iloc[0, missing.columns.get_loc("strike")] = pd.NA
        with self.assertRaisesRegex(ValueError, "finite positive spot and strikes"):
            desk.book(missing)
        alias = tape.iloc[[0]].assign(
            strike=lambda row: row["strike"].map("{:.2f}".format)
        )
        with self.assertRaisesRegex(ValueError, "one row per side and strike"):
            desk.book(pd.concat([tape, alias], ignore_index=True))
        text_strikes = tape.assign(strike=tape["strike"].map("{:.2f}".format))
        self.assertEqual(desk.book(text_strikes).strike(1.0), 100)

    def test_capture_selects_a_listed_expiry_and_requests_only_earlier_history(self):
        from unittest.mock import Mock

        import option_desk as desk

        stock = Mock()
        stock.options = ("2025-02-21", "2025-03-21", "2025-03-25", "2025-06-20")
        tape = chain()

        def side(name, code):
            t = tape[tape.Side.eq(name)].copy()
            return t.assign(
                currency="USD",
                contractSize="REGULAR",
                contractSymbol=[f"SPY250321{code}{int(k*1000):08d}" for k in t.strike],
            )

        calls = side("call", "C")
        stock.option_chain.return_value = SimpleNamespace(
            calls=pd.concat([calls, calls.iloc[:1].assign(contractSize="MINI")]),
            puts=side("put", "P"),
            underlying={
                "symbol": "SPY",
                "regularMarketPrice": 100.0,
                "regularMarketTime": datetime.fromisoformat(
                    tape["Spot time UTC"].iloc[0]
                ).timestamp(),
            },
        )
        stock.history.return_value = pd.DataFrame(
            {"Close": np.arange(30) + 90.0},
            index=pd.bdate_range(end="2025-02-20", periods=30),
        )
        with patch.object(desk.yf, "Ticker", return_value=stock):
            result = desk.capture(history=True, now=pd.Timestamp("2025-02-21T20:00Z"))
        stock.option_chain.assert_called_once_with("2025-03-21")
        self.assertEqual(stock.history.call_args.kwargs["end"], "2025-02-21")
        self.assertEqual(
            (result.Side.eq("close").sum(), result.Side.eq("call").sum()),
            (21, len(calls)),
        )
        self.assertEqual(
            lesson(162).explore(result)["Usable returns"].tolist(), [10, 20]
        )

        # A future spot on the same NY date would pass date-only replay validation.
        # Seoul's next local day is still the same instant/NY date as this capture.
        capture_clock = pd.Timestamp("2025-02-22T05:00:00+09:00")
        stamp = stock.option_chain.return_value.underlying
        stamp["regularMarketTime"] = capture_clock.timestamp()
        with patch.object(desk.yf, "Ticker", return_value=stock):
            self.assertEqual(
                desk.capture(now=capture_clock)["Spot time UTC"].unique().tolist(),
                ["2025-02-21T20:00:00+00:00"],
            )
            stamp["regularMarketTime"] += 1
            with self.assertRaisesRegex(ValueError, "after the capture clock"):
                desk.capture(now=capture_clock)
            stamp["regularMarketTime"] = float("inf")
            with self.assertRaisesRegex(
                ValueError, "valid SPY underlying quote timestamp"
            ):
                desk.capture(now=capture_clock)
            with self.assertRaisesRegex(ValueError, "must have a timezone"):
                desk.capture(now=pd.Timestamp("2025-02-21T20:00"))

            stamp["regularMarketTime"] = capture_clock.timestamp()
            # Decimal strikes and numeric strings are legitimate when the encoded value agrees.
            fractional = calls.loc[calls.strike.eq(104)].assign(
                strike="104.125", contractSymbol="SPY250321C00104125"
            )
            original = stock.option_chain.return_value.calls
            stock.option_chain.return_value.calls = pd.concat(
                [
                    original.loc[original.strike.ne(104)],
                    fractional,
                    fractional.assign(
                        strike="106", contractSymbol="SPY1250321C00106000"
                    ),
                ]
            )
            accepted = desk.capture(now=capture_clock)
            self.assertTrue(accepted.strike.eq(104.125).any())
            self.assertFalse(accepted.strike.eq(106).any())  # nonstandard root
            # The label looks like the right root, expiry and side, but encodes a different strike.
            stock.option_chain.return_value.calls = fractional.assign(strike="104.150")
            with self.assertRaisesRegex(
                ValueError, "symbol and reported strike must agree"
            ):
                desk.capture(now=capture_clock)
