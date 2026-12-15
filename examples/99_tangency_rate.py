r"""Find the tangency fund for an assumed cash rate

Which risky mix gives the most estimated excess return per unit of risk?

For assumed annual cash rates of 0%, 2% and 4%, search the grid for the highest positive Sharpe slope. Show when no risky mix beats cash.

Compare the chosen weights across cash rates. Why does subtracting the same number from every mean sometimes change the ranking?

Cash rates are assumptions, not Treasury quotes. A zero-volatility positive excess has no finite slope; the lab refuses that case.

Theory
------
**Measure the slope from cash.** Plot volatility horizontally and expected return vertically.
Start at zero volatility and the cash rate. The line to each portfolio rises by its return
above cash. The steepest positive slope identifies the highest Sharpe ratio on the grid.

Maximize \(S=(\mu_p-r_f)/\sigma_p\). Subtracting a different cash rate changes the numerator, but different portfolios have different denominators. If all estimated excess means are nonpositive, a lender has no reason to leave cash for this trade-off.

**Desk check: separate a funding change from a new portfolio.** Hold the weights fixed first. Raising the annual cash rate by one percentage point cuts the Sharpe ratio of a 10%-volatility book by 0.10; it cuts that of a 20%-volatility book by 0.05. Only then rerun the search. A different winner need not reflect a new equity forecast. A positive premium with zero measured risk calls for checking stale prices, not reporting an infinite investment opportunity.
"""

import lab
import modern_portfolio as m
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Find the tangency fund for an assumed cash rate",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    g = m.grid(m.returns(frame))
    rows = []
    for rate in (0.0, m.CASH, 0.04):
        fund = m.tangency(g, rate)
        slope = (fund["mean"] - rate) / fund.vol if fund is not None else np.nan
        rows.append(
            {"Cash rate %": 100 * rate, **m.cash_mix(fund, 1, rate), "Sharpe": slope}
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
