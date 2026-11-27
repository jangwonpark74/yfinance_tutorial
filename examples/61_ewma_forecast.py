"""Forecast next-session risk with EWMA

How does an exponentially decaying variance forecast respond to a large move?

Read the saved adjusted closes for SPY in date order.
Estimate tomorrow’s variance from returns available today and align the forecast with its target session.

Increase lambda. Does a shock affect the forecast more slowly or more quickly?

The uncentered recursion assumes negligible daily mean. The seed and chosen decay affect early estimates.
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
