"""Stress a rebalancing rule with one-way costs

At what rate do trading frictions erode a constant-mix illustration?

Read the saved adjusted closes for SPY, TLT in date order.
Hold the gross strategy fixed. For each fee scenario, reconcile the ending wealth gap to fees paid plus the return those fees would have earned.

Replace later returns with zeros. When does the sum of cash fees equal the final gap, and how can a later loss change that answer?

Flat proportional fees omit spreads that vary with liquidity, market impact, taxes and financing.

Theory
------
A fee in basis points is charged on the notional traded, not on every dollar held each day.
Trading 20% of wealth at 5 bp costs 1 bp of wealth under this convention. The account then
earns the gross portfolio return on what remains: net growth = (1 − fee fraction) × (1 +
gross return). Gross and net balances therefore compound on different bases. Their ending gap
need not equal a simple sum of quoted fee rates.
For 100 initial units, a fee actually paid is the period's fee fraction times
the net account's opening wealth. To express that fee in terminal units, grow
it by the gross factors from the fee's own period through the end. The
difference between those two amounts is the foregone investment P&L; it can
be negative when the remaining investment path loses money. Their sum
reconciles the gross-minus-net terminal gap in this fixed-rule model.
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


def fee_bridge(book, cost_bps):
    """Return cash fees and foregone investment P&L per 100 initial wealth units."""
    opening_net = 100 * (1 + book.Net).cumprod().shift(fill_value=1.0)
    paid = opening_net * book.Traded * cost_bps / 10_000
    remaining_growth = (1 + book.Gross).iloc[::-1].cumprod().iloc[::-1]
    return paid.sum(), (paid * (remaining_growth - 1)).sum()


def explore(frame):
    r = q.returns(frame)
    targets = pd.DataFrame(0.5, index=r.index, columns=r.columns)
    rows = []
    for bps in (0, 5, 10, 25):
        book = q.account(r, targets, bps)
        gross = 100 * ((1 + book.Gross).prod() - 1)
        net = 100 * ((1 + book.Net).prod() - 1)
        paid, foregone = fee_bridge(book, bps)
        rows.append(
            {
                "Fee bp": bps,
                "Gross return %": gross,
                "Net return %": net,
                "Drag pp": gross - net,
                "Fees paid per 100": paid,
                "Foregone P&L per 100": foregone,
                "Sum of traded fractions": book.Traded.sum(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
