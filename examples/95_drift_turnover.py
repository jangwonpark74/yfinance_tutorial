"""Measure trading against drifted holdings

Why is turnover nonzero even when an allocation target never changes?

Read the saved adjusted closes for SPY, TLT in date order.
Rebalance to equal weight every 21 observations and compare the target with holdings after market drift.

Replace both asset return paths with the same series. What turnover remains after inception?

Traded percent is the sum of absolute risky-asset changes, not half-turnover. A 10% switch between two ETFs trades 20% of wealth.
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
    book = q.account(r, targets)
    traded = book.loc[dates, "Traded"] * 100
    return (
        pd.DataFrame(
            {
                "Drift-aware traded %": traded,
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
