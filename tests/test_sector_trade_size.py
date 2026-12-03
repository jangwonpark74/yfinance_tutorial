import unittest

import numpy as np
import pandas as pd
import quant_input as q
from ml_research import dataset, experiment
from sector_replay import load_panel
from sector_trade_size import (
    FEE_BP,
    median_dollar_volume,
    order_fractions,
    summarize,
    trade_legs,
)


class SectorTradeSize(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel, _ = load_panel()
        cls.predictions = experiment(dataset(cls.panel))["predictions"]
        cls.proxy = median_dollar_volume(cls.panel)

    def test_signed_legs_reconcile_to_the_funded_accounts_buys_and_sells(self):
        def wide(field):
            return self.predictions.pivot(index="Exit", columns="Ticker", values=field)

        returns, weights = wide("Return"), wide("Ridge weight")
        signed, opening = order_fractions(returns, weights)
        book = q.account(returns, weights, FEE_BP, trade_legs=True, exact_funding=True)
        np.testing.assert_allclose(signed.clip(lower=0).sum(axis=1), book.Bought)
        np.testing.assert_allclose(-signed.clip(upper=0).sum(axis=1), book.Sold)
        pd.testing.assert_series_equal(
            opening, (1 + book.Net).cumprod().shift(fill_value=1.0)
        )

    def test_archive_counts_and_largest_ridge_leg(self):
        legs = trade_legs(self.predictions, self.proxy)
        audit = summarize(legs)
        counts = audit.pivot(
            index="Starting NAV USD",
            columns="Method",
            values="Rebalances above 5% proxy",
        )
        self.assertEqual(counts["Equal weight"].tolist(), [0, 0, 0])
        self.assertEqual(counts["Ridge"].tolist(), [0, 10, 27])
        self.assertEqual(counts["Stumps"].tolist(), [0, 11, 31])
        highest = audit[audit["Starting NAV USD"].eq(100_000_000)].set_index("Method")
        ridge = highest.loc["Ridge"]
        self.assertEqual(ridge["Largest leg ticker"], "XLRE")
        self.assertEqual(ridge["Largest leg entry"], "2025-06-16")
        self.assertAlmostEqual(ridge["Largest signed leg USD"], 35_092_053.77, places=2)
        self.assertAlmostEqual(ridge["Largest leg % of proxy"], 21.412299, places=5)

    def test_liquidity_uses_only_decision_date_and_earlier_marks(self):
        clock = self.predictions.iloc[0]
        signal, exit_date = clock["Signal date"], clock["Exit"]
        before = trade_legs(self.predictions, self.proxy)
        changed = self.panel.copy()
        changed.loc[changed.Date.gt(signal), "Volume"] *= 10
        revised = trade_legs(self.predictions, median_dollar_volume(changed))
        pd.testing.assert_frame_equal(
            before.loc[before.Exit.eq(exit_date)],
            revised.loc[revised.Exit.eq(exit_date)],
        )
        with self.assertRaisesRegex(ValueError, "prior dollar-volume proxy"):
            trade_legs(self.predictions, self.proxy.drop(index=signal))


if __name__ == "__main__":
    unittest.main()
