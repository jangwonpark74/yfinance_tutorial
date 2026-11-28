"""Estimate overlap from two top-holdings lists

What minimum shared equity weight can you document for SPY and QQQ?

Fetch each disclosed top-holdings list and align symbols exactly.
For shared symbols take the smaller fund weight. It is the amount both funds report holding.
Sort those contributions and accumulate a partial overlap estimate without filling missing weights in the source columns.

Would adding more holdings from both funds reduce the true overlap if weights and reporting dates stayed fixed?

Disclosed overlap is not total overlap; omitted holdings may overlap too. Differing disclosure dates weaken the comparison.

Theory
------
Imagine investing one dollar in each fund and matching the dollars held in the same security.
If a name gets eight cents in SPY and three in QQQ, only three cents can be paired; the other
five have no counterpart in QQQ. Summing these smaller weights counts matched exposure once.
Applied only to jointly disclosed top holdings, this is a lower bound for long-only full
portfolios on a common date, not evidence that the undisclosed names differ.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("funds_data.top_holdings", "Disclosed common weight", 2)


def fetch():
    weights = {}
    for name in ("SPY", "QQQ"):
        weights[name] = lab.check(yf.Ticker(name).funds_data.top_holdings)[
            "Holding Percent"
        ]
    return pd.DataFrame(weights).rename_axis("Symbol").reset_index()


def explore(frame):
    shared = frame.dropna(subset=["SPY", "QQQ"]).copy()
    if shared.empty:
        raise ValueError("no jointly disclosed weighted holdings")
    shared["Shared weight %"] = 100 * shared[["SPY", "QQQ"]].min(axis=1)
    shared = shared.sort_values("Shared weight %", ascending=False)
    shared["Cumulative overlap %"] = shared["Shared weight %"].cumsum()
    return shared


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
