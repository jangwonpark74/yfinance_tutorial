r"""Put uncertainty around the estimated mean

How precisely can a short daily history identify an annual equity or bond premium?

Estimate annual mean excess return over 2% cash. Alongside it show a normal-approximation interval based on the daily sample standard deviation and observation count.

Duplicate the sequence as a thought experiment. What does the independence-based standard error do, and why is that extra confidence not earned?

The interval assumes independent, identically distributed daily returns and a normal approximation. It is not a prediction interval or a robust test under serial dependence.

Theory
------
**Separate daily variation from estimation error.** Volatility measures the spread of daily
returns. The standard error measures how precisely those returns estimate a mean. Under
independence, quadrupling the observation count halves the standard error if volatility stays
constant.

The estimated annual mean premium is \(252\bar r-r_f\); its standard error is \(252s/\sqrt{n}\), not annual volatility divided by the square root of the daily count. Subtracting fixed cash changes the center, not the sampling uncertainty. The interval shown is the center plus or minus 1.96 standard errors.

**Desk check: is the equity premium larger than the gold premium?** Do not compare the endpoints of two separate intervals. Form the daily paired difference, SPY minus GLD, and estimate its mean and standard error. Its variance includes minus twice the stock–gold covariance; the shared shocks matter. For persistent returns, compare a lag-adjusted standard error as in Lab 66. Neither interval answers how much either ETF might lose next year.
"""

import lab
import modern_portfolio as m
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download · Adj Close", "Put uncertainty around the estimated mean", 3)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    r = m.returns(frame)
    center = m.YEAR * r.mean() - m.CASH
    se = m.YEAR * r.std() / np.sqrt(len(r))
    return q.by_asset(
        {
            "Premium %": 100 * center,
            "SE pp": 100 * se,
            "Lower %": 100 * (center - 1.96 * se),
            "Upper %": 100 * (center + 1.96 * se),
            "Returns": pd.Series(len(r), index=r.columns),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
