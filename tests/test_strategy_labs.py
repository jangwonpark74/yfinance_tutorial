"""Check indicator definitions and that appending future sessions cannot revise a signal."""

import unittest

import numpy as np
import pandas as pd
import trade_replay as tr
from test_course import EXAMPLES, load, original_example
from test_trade_replay import saved


def lesson(n):
    return load(original_example(n))


def ema_tie_bars():
    close = np.array([100.0] * 31 + [110.0, 112.0, 114.0])
    dates = pd.bdate_range("2025-02-03", periods=len(close)).strftime("%Y-%m-%d")
    bars = pd.DataFrame(
        {
            "Date": dates,
            "Ticker": "SPY",
            "Open": close,
            "High": close,
            "Low": close,
            "Close": close,
            "Adj Close": close / 2,
            "Volume": 1000,
        }
    )
    bars.loc[32, ["Open", "Low"]] = 109.0
    return bars


class StrategyLabs(unittest.TestCase):
    def test_zscore_excludes_signal_close_from_reference_distribution(self):
        close = pd.Series([100.0, 102.0] * 10 + [97.0])
        module = lesson(136)
        out = module.decide(pd.DataFrame({"Adj Close": close}))
        expected = (97 - 101) / np.std(close.iloc[:20], ddof=1)
        self.assertAlmostEqual(out[module.SCORE].iloc[-1], expected)
        self.assertEqual(out["Rule state"].iloc[-1], "Enter")
        self.assertTrue(out["Rule state"].iloc[:20].eq("Unavailable").all())

    def test_undefined_rsi_and_range_are_not_oversold(self):
        flat = pd.DataFrame(
            {"Adj Close": [100, 100, 100], "High": 100, "Low": 100, "Close": 100}
        )
        for n in (137, 140):
            m = lesson(n)
            self.assertTrue(m.decide(flat)["Rule state"].eq("Unavailable").all())
        self.assertEqual(
            lesson(137)
            .decide(pd.DataFrame({"Adj Close": [100, 99, 98]}))["Rule state"]
            .iloc[-1],
            "Enter",
        )

    def test_floor_reclaim_and_breakout_require_distinct_events(self):
        m = lesson(143)
        b = pd.DataFrame({"Low": [100.0] * 10 + [98], "Close": [101.0] * 10 + [100]})
        self.assertEqual(m.decide(b)["Rule state"].iloc[-1], "Enter")
        b.loc[10, "Close"] = 99
        self.assertEqual(m.decide(b)["Rule state"].iloc[-1], "Cash")
        b = pd.DataFrame({"High": [101.0] * 20 + [105], "Close": [100.0] * 20 + [104]})
        self.assertEqual(lesson(146).decide(b)["Rule state"].iloc[-1], "Enter")

    def test_all_rule_readings_match_as_of_prefixes(self):
        # Include early warm-up, a major 2025 price break and the last evaluation month.
        for n in range(136, 151):
            path = original_example(n)
            with self.subTest(lesson=path.stem):
                m = load(path)
                bars = tr.checked_bars(saved(path)[0])
                full = m.decide(bars)
                for end in [bars.index[9], "2025-04-04", "2025-12-01"]:
                    pd.testing.assert_frame_equal(
                        m.decide(bars.loc[:end]), full.loc[:end]
                    )
                if n == 150:
                    r = m.explore(saved(path)[0])
                    self.assertEqual(r.Branch.nunique(), 2)
                    self.assertAlmostEqual(
                        r.groupby("Branch")["Net USD"].sum().sum(),
                        r["Equity USD"].iloc[-1] - tr.START_USD,
                    )

    def test_ema_cross_after_a_tie_can_fill_only_on_the_next_session(self):
        bars = ema_tie_bars()
        dates = bars.Date.tolist()
        replay = lesson(147).explore
        rows = replay(bars).set_index("Signal date")
        self.assertTrue(rows["Rule state"].iloc[:30].eq("Unavailable").all())
        self.assertEqual(
            rows["Rule state"].iloc[30:].tolist(), ["Cash", "Enter", "Cash"]
        )
        event = rows.loc[dates[31]]
        self.assertAlmostEqual(event["EMA 10"], 50 + (55 - 50) * 2 / 11)
        self.assertAlmostEqual(event["EMA 30"], 50 + (55 - 50) * 2 / 31)
        self.assertAlmostEqual(event["EMA spread"], event["EMA 10"] - event["EMA 30"])
        self.assertEqual(
            (event["Prior EMA spread"], event["Trade date"], event.Shares),
            (0, dates[32], 89),
        )
        self.assertAlmostEqual(
            event["Net USD"], 89 * (112 - 109 - (112 + 109) * 0.0005)
        )
        # A gap through the limit changes the fill, not yesterday's closing event.
        bars.loc[32, ["Open", "High"]] = 114.0
        missed = replay(bars).set_index("Signal date").loc[dates[31]]
        self.assertEqual(
            (missed["Rule state"], missed.Requested, missed.Shares, missed["Net USD"]),
            ("Enter", 89, 0, 0),
        )

    def test_ema_cli_shows_a_missed_event_beyond_the_preview_and_exports_all_sessions(
        self,
    ):
        import json
        import subprocess
        import sys
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from examples.practice_data import PROVIDER

        bars = ema_tie_bars()
        bars.loc[32, ["Open", "High"]] = 114.0
        path = next(EXAMPLES.glob("173_*.py"))
        with TemporaryDirectory() as directory:
            case, export = Path(directory) / "case.json", Path(directory) / "result.csv"
            for stop, crosses in [(len(bars), 1), (32, 0)]:
                sample = bars.iloc[:stop]
                case.write_text(
                    json.dumps(
                        dict(
                            lesson=path.stem,
                            provider=PROVIDER,
                            scenario="tie-test",
                            columns=list(sample),
                            rows=sample.values.tolist(),
                        )
                    )
                )
                out = subprocess.run(
                    [
                        sys.executable,
                        str(path),
                        "--input",
                        str(case),
                        "--csv",
                        str(export),
                    ],
                    check=True,
                    text=True,
                    capture_output=True,
                ).stdout
                with self.subTest(crossovers=crosses):
                    self.assertIn(f"Bullish crossovers: {crosses}", out)
                    self.assertIn("Filled round trips: 0", out)
                    self.assertEqual(len(pd.read_csv(export)), stop - 1)
                    if crosses:
                        self.assertIn(bars.Date.iloc[31], out)
                        self.assertIn(bars.Date.iloc[32], out)
