"""A sector comparison must change the instrument, not the trading experiment."""

import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import trade_replay as tr
from lab_ids import new_id
from test_course import ROOT, load, original_example


class SectorReplays(unittest.TestCase):
    def test_panel_rejects_a_missing_session_or_symbol_even_if_other_assets_are_complete(
        self,
    ):
        import sector_replay as sectors

        panel, _ = sectors.load_panel()
        for damaged in (
            panel.drop(panel.index[0]),
            panel[panel.Ticker != "XLE"],
            pd.concat([panel, panel.iloc[:1]]),
        ):
            with self.subTest(rows=len(damaged)), self.assertRaises(ValueError):
                sectors.validate_panel(damaged)

    def test_all_strategy_sector_pairs_have_matched_prices_accounts_and_visible_results(
        self,
    ):
        import sector_replay as sectors

        panel, stamp = sectors.load_panel()
        self.assertEqual(
            set(sectors.SECTORS),
            set("XLC XLY XLP XLE XLF XLV XLI XLK XLB XLRE XLU".split()),
        )
        self.assertEqual(len(sectors.SECTORS), len(set(sectors.SECTORS.values())))
        summary = pd.read_csv(ROOT / "assets/sector_trading_summary.csv").set_index(
            ["Lab", "Ticker"]
        )
        self.assertEqual(
            summary.index.tolist(),
            [(new_id(n), t) for n in range(112, 151) for t in sectors.SECTORS],
        )
        prices = {
            t: f.set_index("Date").sort_index() for t, f in panel.groupby("Ticker")
        }
        for n in range(112, 151):
            path = original_example(n)
            page = (
                (ROOT / f"lessons/{path.stem}.html")
                .read_text()
                .split('id="sector-comparison"', 1)[1]
                .split("</section>", 1)[0]
            )
            ledger = pd.read_csv(ROOT / f"assets/sector_ledgers/{path.stem}.csv.gz")
            self.assertEqual(set(ledger.Ticker), set(sectors.SECTORS))
            for ticker, sector in sectors.SECTORS.items():
                with self.subTest(lab=n, ticker=ticker):
                    row = summary.loc[(new_id(n), ticker)]
                    days = ledger[ledger.Ticker == ticker].reset_index(drop=True)
                    self.assertIn(ticker, page)
                    self.assertIn(sector, page)
                    self.assertEqual((row.Sector, row["Captured UTC"]), (sector, stamp))
                    bars = prices[ticker]
                    test = bars.loc["2025-01-01":"2025-12-31"]
                    # Separate opportunity-cost reference; includes nights and distributions.
                    previous_close = bars.loc[
                        bars.index < test.index[0], "Adj Close"
                    ].iloc[-1]
                    hold = 100 * (test["Adj Close"].iloc[-1] / previous_close - 1)
                    self.assertAlmostEqual(row["Passive hold % (before fees)"], hold)
                    self.assertEqual(days["Trade date"].tolist(), test.index.tolist())
                    np.testing.assert_allclose(
                        days[["Open USD", "Close USD"]], test[["Open", "Close"]]
                    )
                    self.assertEqual(
                        days["Signal date"].tolist(),
                        bars.index.to_series().shift().loc[test.index].tolist(),
                    )
                    if n < 136:
                        self.assertTrue(
                            (days["Last fit outcome"] < days["Signal date"]).all()
                        )
                    profit = days.Shares * (
                        (test.Close.to_numpy() - test.Open.to_numpy())
                        - (test.Open.to_numpy() + test.Close.to_numpy())
                        * tr.FEE_BP
                        / 10000
                    )
                    equity = tr.START_USD + profit.cumsum()
                    np.testing.assert_allclose(days["Equity USD"], equity)
                    daily_entry = tr.account(days, np.ones(len(days)))[
                        "Equity USD"
                    ].iloc[-1]
                    self.assertAlmostEqual(
                        row["Net return %"], 100 * profit.sum() / tr.START_USD
                    )
                    self.assertAlmostEqual(
                        row["Excess vs daily entry pp"],
                        100 * (equity.iloc[-1] - daily_entry) / tr.START_USD,
                    )
                    self.assertEqual(row["Filled round trips"], days.Shares.gt(0).sum())
                    self.assertAlmostEqual(
                        row["Worst drawdown %"],
                        100
                        * (equity / equity.cummax().clip(lower=tr.START_USD) - 1).min(),
                    )
                    if n == 135:
                        self.assertAlmostEqual(
                            row["Stress net return %"],
                            100
                            * (days["Stress equity USD"].iloc[-1] / tr.START_USD - 1),
                        )

    def test_lesson_cli_executes_its_own_method_on_each_sector(self):
        import sector_replay as sectors

        panel, _ = sectors.load_panel()
        for n in [132, 136]:  # calibrated model and fixed rule
            path = original_example(n)
            with self.subTest(lab=n), TemporaryDirectory() as tmp:
                out = Path(tmp) / "cases.csv"
                p = subprocess.run(
                    [sys.executable, str(path), "--sectors", "--csv", str(out)],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(p.returncode, 0, p.stderr)
                rows = pd.read_csv(out).set_index("Ticker")
                self.assertEqual(list(rows.index), list(sectors.SECTORS))
                for ticker in sectors.SECTORS:
                    expected = load(path).explore(
                        panel.loc[panel.Ticker == ticker].copy()
                    )
                    self.assertAlmostEqual(
                        rows.loc[ticker, "Ending USD"], expected["Equity USD"].iloc[-1]
                    )
