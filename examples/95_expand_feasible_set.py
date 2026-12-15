r"""Can adding gold raise the minimum attainable risk?

What changes if gold becomes eligible but nobody has to buy it?

Search the stock–bond edge, then search the full three-ETF grid for the lowest variance. Leave every old portfolio eligible.

Compare the stock–bond weights with the second row. Make GLD an exact copy of SPY and try again.

Minimum means minimum on this long-only grid for this sample. Estimated risk may rise on new dates.

Theory
------
**Keep zero gold available.** Every stock and bond allocation remains feasible when gold is
optional. Searching the expanded set can therefore lower the minimum estimated variance or
leave it unchanged. A mandatory gold allocation would remove the old choices.

Minimize \(w^\top\Sigma w\) subject to nonnegative weights summing to one. We enumerate integer units summing to 30; one unit is one thirtieth of the budget. The best grid point is an approximation to the continuous global minimum.

**Desk check: give the new asset a fair trial.** Compare the minima on exactly the same dates. If adding a newer ETF shortens the estimation window, a change in the minimum can come from dropping a crisis, not adding diversification. Here the two-asset set is the zero-gold edge of the three-asset grid. A higher fitted minimum after adding gold would be a data or implementation error; a higher later volatility would not.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Can adding gold raise the minimum attainable risk?",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    g = m.grid(m.returns(frame))
    sets = {"Stocks and bonds": g[g.GLD == 0], "Gold eligible": g}
    return pd.DataFrame(
        [
            {"Universe": name, **m.report(s.loc[s["var"].idxmin()])}
            for name, s in sets.items()
        ]
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
