"""Forecast next-session risk with EWMA

How does an exponentially decaying variance forecast respond to a large move?

Read the saved adjusted closes for SPY in date order.
Estimate tomorrow’s variance from returns available today and align the forecast with its target session.

Increase lambda. Does a shock affect the forecast more slowly or more quickly?

The uncentered recursion assumes negligible daily mean. The seed and chosen decay affect early estimates.

Theory
------
The model updates variance, not volatility: next variance = 0.94 × prior variance + 0.06 ×
today’s squared return. Expressed in percent units, a 1% prior daily volatility and a ±3% day
give a next variance of 1.48 percent-squared, hence volatility of about 1.22%. The estimate
rises after either sign of surprise. The shift puts that new estimate beside the following
day’s outcome. A single absolute move is only a noisy comparison with predicted volatility,
not the true volatility for that date.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = ("yf.download + ewma forecast", "Forecast next-session risk with EWMA", 3)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    r = q.returns(frame)["SPY"]
    lam = 0.94
    variance = r.pow(2).ewm(alpha=1 - lam, adjust=False, min_periods=20).mean().shift(1)
    return (
        pd.DataFrame(
            {
                "Forecast daily %": 100 * np.sqrt(variance),
                "Absolute move %": 100 * r.abs(),
            }
        )
        .dropna()
        .tail(20)
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
