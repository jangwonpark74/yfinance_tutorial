r"""Forecast next-session risk with EWMA

How does an exponentially decaying variance forecast respond to a large move?

Read the saved adjusted closes for SPY in date order.
Compare two fixed decay settings on matching target dates and print the last input date.

Find a large move. Which decay reacts more at the next observation, and which remembers it longer?

The uncentered recursion assumes negligible daily mean. The seed and chosen decay affect early estimates.

Theory
------
The model updates variance, not volatility: \[\sigma_{t+1}^{2}=0.94\,\sigma_t^{2}+0.06\,r_t^{2}\]. Expressed in percent units, a 1% prior daily volatility and a ±3% day
give a next variance of 1.48 percent-squared, hence volatility of about 1.22%. The estimate
rises after either sign of surprise. The shift puts that new estimate beside the following
day’s outcome. A single absolute move is only a noisy comparison with predicted volatility,
not the true volatility for that date.

Compare \(\lambda=0.94\) with \(\lambda=0.98\). The larger value puts 2% rather than 6% weight on
the newest squared return, so the immediate response is smaller and older shocks
decay more slowly. A shock’s weight halves after \(\frac{\log(0.5)}{\log(\lambda)}\) updates, about
11.2 and 34.3 observations respectively. Both series seed with the first squared
return and wait for 20 prior observations before printing a forecast. The dates are
observed bars, not a check against an exchange calendar. This is a fixed-parameter
comparison, not selection of the best forecast from the displayed outcomes.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = ("yf.download + ewma forecast", "Forecast next-session risk with EWMA", 3)


def fetch():
    return q.adjusted("SPY")


def forecast_variance(returns, decay):
    return returns.pow(2).ewm(alpha=1 - decay, adjust=False, min_periods=20).mean().shift(1)


def explore(frame):
    r = q.returns(frame)["SPY"]
    variance = forecast_variance(r, 0.94)
    slower_variance = forecast_variance(r, 0.98)
    last_input_date = r.index.to_series().shift(1)
    return (
        pd.DataFrame(
            {
                "Forecast daily %": 100 * np.sqrt(variance),
                "Slow forecast daily %": 100 * np.sqrt(slower_variance),
                "Absolute move %": 100 * r.abs(),
                "Last input date": last_input_date,
            }
        )
        .dropna()
        .tail(20)
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
