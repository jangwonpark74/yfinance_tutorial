import unittest

import numpy as np
import pandas as pd
from ml_research import dataset, experiment, fee_audit
from sector_partial_fills import experiment_at_cap, replay
from sector_replay import load_panel
from sector_trade_size import median_dollar_volume


class SectorPartialFills(unittest.TestCase):
    def test_partial_fills_carry_holdings_and_buy_only_with_available_cash(self):
        returns = pd.DataFrame({"A": [1.0, 0.0], "B": [0.0, 0.0]})
        weights = pd.DataFrame(0.5, index=returns.index, columns=returns.columns)
        caps = pd.DataFrame({"A": [40.0, 5.0], "B": [100.0, 100.0]})
        path = replay(returns, weights, nav=100.0, fee_bp=0, cap_usd=caps)
        np.testing.assert_allclose(path["Opening NAV USD"], [100.0, 140.0])
        np.testing.assert_allclose(path["Sold USD"], [0.0, 5.0])
        np.testing.assert_allclose(path["Bought USD"], [90.0, 15.0])
        np.testing.assert_allclose(path["Post-fill cash USD"], [10.0, 0.0])
        self.assertAlmostEqual(path["Capped buys funded %"].iloc[-1], 75.0)
        self.assertTrue(path["Constrained"].all())

        frozen = replay(returns, weights, nav=100.0, fee_bp=5, cap_usd=caps * 0)
        self.assertTrue(
            frozen[["Sold USD", "Bought USD", "Fees USD"]].eq(0).all().all()
        )
        self.assertTrue(frozen["Ending NAV USD"].eq(100).all())

    def test_archive_cap_sensitivity_and_unlimited_control(self):
        tape, _ = load_panel()
        predictions = experiment(dataset(tape))["predictions"]
        summary, ledger = experiment_at_cap(predictions, median_dollar_volume(tape))
        key = ["Method", "Fee bp per traded dollar"]
        capped = summary.query("Scenario != 'Uncapped'").set_index(key).sort_index()
        unlimited = summary.query("Scenario == 'Uncapped'").set_index(key).sort_index()
        baseline = fee_audit(predictions).set_index(key).loc[unlimited.index]
        np.testing.assert_allclose(
            unlimited["Net return %"], baseline["Net return %"], atol=1e-10
        )
        self.assertTrue(unlimited["Constrained rebalances"].eq(0).all())
        self.assertAlmostEqual(
            capped.at[("Stumps", 5), "Net return %"], 17.40, places=2
        )
        self.assertAlmostEqual(capped.at[("Ridge", 5), "Net return %"], 17.24, places=2)
        self.assertAlmostEqual(
            capped.at[("Stumps", 5), "Peak post-fill cash %"], 29.76, places=2
        )
        self.assertTrue(ledger["Post-fill cash USD"].ge(0).all())
        fee = ledger["Fee bp per traded dollar"] / 10_000
        np.testing.assert_allclose(
            ledger["Fees USD"], fee * (ledger["Bought USD"] + ledger["Sold USD"])
        )


if __name__ == "__main__":
    unittest.main()
