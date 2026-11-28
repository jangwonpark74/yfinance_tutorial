"""Stress a rebalancing rule with one-way costs

At what rate do trading frictions erode a constant-mix illustration?

Read the saved adjusted closes for SPY, TLT in date order.
Hold the gross strategy fixed while varying the cost per dollar of risky notional traded.

Repeat with a 21-observation rebalance interval and compare trading and net drag.

Flat proportional fees omit spreads that vary with liquidity, market impact, taxes and financing.

Theory
------
A fee in basis points is charged on the notional traded, not on every dollar held each day.
Trading 20% of wealth at 5 bp costs 1 bp of wealth under this convention. The account then
earns the gross portfolio return on what remains: net growth = (1 − fee fraction) × (1 +
gross return). Gross and net balances therefore compound on different bases. Their ending gap
need not equal a simple sum of quoted fee rates.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + cost sensitivity",
    "Stress a rebalancing rule with one-way costs",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    r = q.returns(frame)
    targets = pd.DataFrame(0.5, index=r.index, columns=r.columns)
    rows = []
    for bps in (0, 5, 10, 25):
        book = q.account(r, targets, bps)
        gross = 100 * ((1 + book.Gross).prod() - 1)
        net = 100 * ((1 + book.Net).prod() - 1)
        rows.append(
            {
                "Fee bp": bps,
                "Gross return %": gross,
                "Net return %": net,
                "Drag pp": gross - net,
                "Traded wealth multiples": book.Traded.sum(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
