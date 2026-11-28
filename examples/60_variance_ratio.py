"""Test variance scaling across disjoint blocks

Does multi-day log-return variance scale in proportion to the horizon?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare variance of complete five-day sums to five times the daily variance on exactly those days.

Compare two anchors one observation apart. Is the apparent departure from one stable?

This is a descriptive non-overlapping variance ratio, not a heteroskedasticity-robust hypothesis test.

Theory
------
Five log returns add to a five-session log return. Its variance is the sum of the five daily
variances plus twice the sum of the pairwise covariances. With common variance and no serial
covariance the population ratio to five times daily variance is one; positive or negative
serial covariance can move it in either direction. Nonoverlapping blocks avoid counting a day
twice, but greatly reduce the number of five-day observations. A ratio away from one is not
by itself a significance test.

The second anchor skips the first daily log return, then forms its own complete
blocks. Recalculate the daily variance using exactly the returns in those blocks,
not the full history or the baseline anchor’s dates. Report both predetermined
anchors: they share data and are sensitivity checks, not independent tests. A
ratio is undefined with fewer than two complete blocks or zero daily variance.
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


def variance_ratio(log_returns, offset, horizon=5):
    available = log_returns.iloc[offset:]
    days = available.iloc[: len(available) // horizon * horizon]
    blocks = days.groupby(np.arange(len(days)) // horizon).sum()
    daily_variance = days.var(ddof=1)
    # With fewer than two blocks pandas leaves sample variance undefined.
    ratio = blocks.var(ddof=1) / (horizon * daily_variance.where(daily_variance > 0))
    return ratio, len(blocks)


def explore(frame):
    r = np.log1p(q.returns(frame))
    base, base_blocks = variance_ratio(r, offset=0)
    shifted, shifted_blocks = variance_ratio(r, offset=1)
    return q.by_asset({
        "Variance ratio": base,
        "Complete blocks": base_blocks,
        "Shifted variance ratio": shifted,
        "Shifted complete blocks": shifted_blocks,
    })


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
