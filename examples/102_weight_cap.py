r"""Measure the cost of a concentration limit

What return–risk trade-off is lost when no ETF may exceed half the account?

Compare the best positive slope with and without a 50% individual weight cap. Use the same annual cash rate and the same risk and mean estimates.

Tighten the cap to one third. Predict the feasible weights before replaying.

The cap limits capital concentration, not each sleeve’s loss contribution. Any Sharpe cost is an in-sample comparison.

Theory
------
**Run the same search with fewer choices.** Keep the returns, risk estimates and objective
fixed. Remove any portfolio that violates the cap. The remaining set can match the original
best Sharpe ratio only if at least one winning mix survives.

The extra constraints are \(w_i\leq 0.5\) for all assets. Compare selected weights and slopes. A cap can be nonbinding, so identical rows can be the right answer.

**Desk check: a capital limit is not a risk limit.** Compare each weight with its share of total variance, \(w_i(\Sigma w)_i/(w^\top\Sigma w)\), when book variance is positive. A holding at 50% of capital can supply more than 50% of variance; a hedge can even have a negative variance share. Read the fitted Sharpe difference as the sample price of the cap, then check whether the risk concentration the committee cared about actually fell.
"""

import lab
import modern_portfolio as m
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download · Adj Close", "Measure the cost of a concentration limit", 3)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    g = m.grid(m.returns(frame))
    rows = []
    for cap in (1.0, 0.5):
        allowed = g[g[list(m.ASSETS)].max(axis=1) <= cap]
        fund = m.tangency(allowed)
        slope = (fund["mean"] - m.CASH) / fund.vol if fund is not None else np.nan
        rows.append(
            {
                "Cap %": 100 * cap,
                "Eligible mixes": len(allowed),
                **m.cash_mix(fund, 1),
                "Sharpe": slope,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
