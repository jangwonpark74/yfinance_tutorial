r"""Stress a rebalancing rule with one-way costs

At what rate do trading frictions erode a constant-mix illustration?

Read the saved adjusted closes for SPY, TLT in date order.
Hold the gross strategy fixed. For each fee scenario, reconcile the ending wealth gap to fees paid plus the return those fees would have earned.

Replace later returns with zeros. When does the sum of cash fees equal the final gap, and how can a later loss change that answer?

Flat proportional fees omit spreads that vary with liquidity, market impact, taxes and financing.

Theory
------
Fees apply to the dollars that change hands. If you trade one fifth of the account at 5 basis points
per dollar traded, you spend 1 basis point of the whole account. One basis point is one hundredth of
a percent. The money spent on the fee can't earn the subsequent return.

In \(G_{\mathrm{net}}=(1-f)(1+r_{\mathrm{gross}})\), f is the fee as a fraction of opening wealth,
not the quoted rate per dollar traded. The two factors say “pay first, then invest what's left.”
That's why the difference between ending balances need not equal the sum of cash fees.

For 100 initial units, a fee actually paid is the period's fee fraction times the net account's
opening wealth. To express that fee in terminal units, grow it by the gross factors from the fee's
own period through the end. The difference between those two amounts is the foregone investment P&L;
it can be negative when the remaining investment path loses money. Their sum reconciles the
gross-minus-net terminal gap in this fixed-rule model.

**Worked case: the same cash fee can leave different terminal gaps.** Run `--terminal-case`.
Two synthetic accounts start at 100 and each pays 1 to enter a single position.
There is no price move on entry and no later trading. One position then gains
20%; the other loses 20%. Both pay exactly 1 in cash fees. The gain leaves gross
and net balances of 120 and 118.80; the loss leaves 80 and 79.20.

\[
W^{\mathrm{gross}}-W^{\mathrm{net}}=F(1+r)=F+Fr .
\]

Here \(F=1\) is the opening fee and \(r\) is the subsequent return. The
final gaps are 1.20 and 0.80. The fee did not change. In the losing path the
cash spent on the fee would itself have lost 0.20 if invested. This isolates
compounding under a fixed trading rule; it is not a claim that trading or
paying fees can improve wealth.
"""

import sys

import lab
import pandas as pd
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


def terminal_case():
    targets = pd.DataFrame({"Synthetic": [1.0]}, index=[0])
    rows = []
    for label, move in (("Later gain", 0.2), ("Later loss", -0.2)):
        book = q.account(pd.DataFrame({"Synthetic": [0.0, move]}), targets, 100)
        gross, net = (100 * (1 + book[col]).prod() for col in ("Gross", "Net"))
        paid, foregone = fee_bridge(book, 100)
        rows.append((label, gross, net, paid, foregone, gross - net))
    return pd.DataFrame(
        rows,
        columns=[
            "Path",
            "Gross ending wealth",
            "Net ending wealth",
            "Cash fees",
            "Foregone P&L",
            "Terminal gap",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--terminal-case"]:
        print("Original synthetic data: unchanged fee, opposite subsequent returns.")
        print(terminal_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    else:
        lab.run(__file__, fetch, explore)
