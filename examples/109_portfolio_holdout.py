r"""Defend an optimized portfolio against equal weight

After paying for the same daily rebalance policy, did optimization beat a simple three-way split?

Start each frozen book with $100 cash at the last observed 2023 close. Fund the first purchase and every daily reset at five basis points per dollar bought or sold. Compare terminal marks on the same 2024 intervals.

Set the fee to zero and reconcile gross and net ending wealth. Restore the fee and compare the net dollar gap to equal weight for all three books.

Gross and net are simulated total-return wealth. Trading at adjusted-close returns is an approximation, the final positions are marked not liquidated, and one holdout is not validation of an investment strategy.

Theory
------
**Give both strategies the same starting conditions.** Use the same initial cash, trading
dates and fee rate on purchases and sales. Apply the same rebalancing schedule. Even a
constant equal-weight target requires trades when prices change the proportions.

If a trade leaves fraction h of opening wealth after fees, the next wealth multiplier is \(h(1+w^\top r_t)\). Solve for h so the cash left after paying fees really funds the target positions. Compound each book separately. Subtract the equal-weight ending balance only at the end: dollars can be compared directly because all books started with $100.

**Desk check: reconcile the trading bill.** `Traded x NAV` sums absolute buys plus sells divided by each day's opening net wealth; it includes the initial purchase. `Fees paid USD` converts each day's notional back into dollars before charging the fee. Gross minus net ending wealth is a different number: it includes subsequent gains or losses on the cash spent on fees. Compare net wealth to equal weight only after reconciling both books. An all-equity winner may simply have taken more equity risk.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Defend an optimized portfolio against equal weight",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    train, trade, test = m.split(frame)
    rows = []
    for name, fit in m.frozen_books(train).items():
        weights = fit.loc[list(m.ASSETS)]
        targets = pd.DataFrame(
            [weights.to_numpy()] * len(test), columns=test.columns, index=test.index
        )
        fee_bps = 5  # per dollar bought or sold, including initial funding
        ledger = q.account(test, targets, cost_bps=fee_bps, exact_funding=True)
        opening_nav = 100 * (1 + ledger.Net).cumprod().shift(1, fill_value=1)
        rows.append(
            {
                "Book": name,
                "Fit through": train.index[-1],
                "Trade at close": trade,
                "First outcome": test.index[0],
                "Last outcome": test.index[-1],
                "Returns": len(ledger),
                "Gross USD": 100 * (1 + ledger.Gross).prod(),
                "Net USD": 100 * (1 + ledger.Net).prod(),
                "Traded x NAV": ledger.Traded.sum(),
                "Fees paid USD": (opening_nav * ledger.Traded).sum() * fee_bps / 10000,
            }
        )
    out = pd.DataFrame(rows)
    out["Net vs equal USD"] = (
        out["Net USD"] - out.loc[out.Book == "Equal weight", "Net USD"].item()
    )
    return out


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
