"""Estimate zero-target downside deviation

What changes when only shortfalls below zero count as risk?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Square negative returns, average across all days, and compare the resulting scale with total volatility.

Change the daily target from zero to a small positive hurdle and recompute both the shortfall and the numerator.

The Sortino ratio uses zero daily target and a 252-observation convention, not a cash-rate series.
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
