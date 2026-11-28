"""Test variance scaling across disjoint blocks

Does multi-day log-return variance scale in proportion to the horizon?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare variance of complete five-day sums to five times the daily variance on exactly those days.

Shift the block start by one date. Is the apparent departure from one stable?

This is a descriptive non-overlapping variance ratio, not a heteroskedasticity-robust hypothesis test.

Theory
------
Five log returns add to a five-session log return. Its variance is the sum of the five daily
variances plus twice the sum of the pairwise covariances. With common variance and no serial
covariance the population ratio to five times daily variance is one; positive or negative
serial covariance can move it in either direction. Nonoverlapping blocks avoid counting a day
twice, but greatly reduce the number of five-day observations. A ratio away from one is not
by itself a significance test.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + variance ratio",
    "Test variance scaling across disjoint blocks",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = np.log1p(q.returns(frame))
    k = 5
    r = r.iloc[: len(r) // k * k]
    block = r.groupby(np.arange(len(r)) // k).sum()
    daily = r.var()
    ratio = block.var() / (k * daily.where(daily > 0))
    return q.by_asset({"Variance ratio": ratio, "Complete blocks": len(block)})


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
