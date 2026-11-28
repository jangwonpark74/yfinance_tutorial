"""Compare robust and conventional volatility

How much does the risk estimate depend on extreme returns?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare sample standard deviation to a normal-consistent median absolute deviation.

Inject a single extreme observation and compare the two estimators.

A robust estimate describes central dispersion and can understate the size of genuine tail exposures.

Theory
------
Sample volatility squares deviations from the mean; one exceptional return can dominate it.
Median absolute deviation instead finds the typical distance from the median return. The
multiplier 1.4826 puts MAD on the standard-deviation scale for a normal distribution; it is
not a universal conversion for heavy tails. For instance, a series with most days exactly
flat can have zero MAD and still contain a large crash. Robust does not mean comprehensive.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + robust scale",
    "Compare robust and conventional volatility",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    mad = r.sub(r.median()).abs().median()
    scale = 100 * np.sqrt(252)
    return q.by_asset(
        {"Sample vol %": scale * r.std(), "MAD vol %": scale * 1.4826 * mad}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
