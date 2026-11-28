"""Estimate zero-target downside deviation

What changes when only shortfalls below zero count as risk?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Square negative returns, average across all days, and compare the resulting scale with total volatility.

Change the daily target from zero to a small positive hurdle and recompute both the shortfall and the numerator.

The Sortino ratio uses zero daily target and a 252-observation convention, not a cash-rate series.

Theory
------
Downside deviation measures shortfall from a chosen target, here zero. Square each
below-target return, count all other days as zero, average over all days and take the square
root. A single −2% day and three flat days have a daily downside deviation of 1%; taking the
standard deviation of only the losing days would miss the frequency altogether. With no
downside observations the Sortino denominator vanishes, so the lab does not report a finite
reward-to-downside ratio.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + downside deviation",
    "Estimate zero-target downside deviation",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    down = np.sqrt(r.clip(upper=0).pow(2).mean() * 252)
    return q.by_asset(
        {
            "Downside %": 100 * down,
            "Total vol %": 100 * r.std() * np.sqrt(252),
            "Sortino (zero target)": 252 * r.mean() / down.where(down > 0),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
