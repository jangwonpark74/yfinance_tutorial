"""Split the daily second moment by sign

What share of squared movement came from down days?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Accumulate squared negative and positive moves separately, then divide by total squared movement.

Compare downside share with the percentage of negative days. Why can they disagree?

Uses daily observations around zero; it is not intraday realized semivariance.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + partial variance",
    "Split the daily second moment by sign",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    total = r.pow(2).sum().replace(0, np.nan)
    return q.by_asset(
        {
            "Down share %": 100 * r.clip(upper=0).pow(2).sum() / total,
            "Up share %": 100 * r.clip(lower=0).pow(2).sum() / total,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
