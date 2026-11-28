"""Measure trading against drifted holdings

Why is turnover nonzero even when an allocation target never changes?

Read the saved adjusted closes for SPY, TLT in date order.
Rebalance to equal weight every 21 observations and reconcile purchases and sales against drifted holdings.

Replace both asset return paths with the same series. What turnover remains after inception?

These are rebalance-event fractions of pre-trade wealth, not annual fund turnover disclosures. The no-fee cash draw measures net purchases, not trading costs.

Theory
------
The order is the difference between desired and currently held weights, not between two
instructions issued weeks apart. If a 50/50 pair has drifted to 60/40, restoring the same
target sells 10% of wealth and buys 10%. This lab’s absolute risky-notional convention
reports 20% traded, not zero and not the one-way 10% sometimes called turnover. The initial
move from cash also consumes trading notional even though no security is sold.
A 100% purchase from cash has 100% total traded, zero matched buy/sell notional,
and a 100% cash draw. At a fully invested rebalance, matched notional is the
lesser leg: a 10% sale funding a 10% purchase matches 10%, trades 20%, and
draws no net cash. Half of total traded equals matched notional only when the
legs are equal.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + drift turnover",
    "Measure trading against drifted holdings",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    r = q.returns(frame)
    dates = r.index[::21]
    targets = pd.DataFrame(0.5, index=dates, columns=r.columns)
    trades = q.account(r, targets, trade_legs=True).loc[dates] * 100
    bought, sold = trades["Bought"], trades["Sold"]
    cash_draw = bought - sold
    cash_draw = cash_draw.mask(cash_draw.abs() < 1e-12, 0)  # Suppress floating-point dust.
    return (
        pd.DataFrame(
            {
                "Drift-aware traded %": trades["Traded"],
                "Bought %": bought,
                "Sold %": sold,
                "Matched buy/sell %": trades[["Bought", "Sold"]].min(axis=1),
                "Net cash draw %": cash_draw,
                "Target-change proxy %": np.where(
                    np.arange(len(dates)) == 0, 100.0, 0.0
                ),
            },
            index=dates,
        )
        .rename_axis("Date")
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
