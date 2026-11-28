"""Bootstrap an interval for mean daily return

How precisely does one dependent history estimate SPY’s mean return?

Read the saved adjusted closes for SPY in date order.
Resample circular blocks of consecutive returns and compare quantiles of the resampled means.

Double the block length and rerun. Does the interval necessarily widen?

Circular wrapping joins the end to the beginning. The interval assumes the window is informative about a stable process.

Theory
------
Resampling a single day at a time breaks the ordering of a losing streak. Drawing contiguous
blocks instead keeps the neighboring returns inside each selected block together; the wrap
from the end back to the start lets every day be a possible starting point. A longer block
preserves more local dependence but offers fewer distinct stretches in a resampled history.
The percentiles describe uncertainty about the mean daily return, not the range containing
95% of future daily returns.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + block bootstrap",
    "Bootstrap an interval for mean daily return",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    r = q.returns(frame)["SPY"].to_numpy()
    n = len(r)
    rng = np.random.default_rng(67)
    rows = []
    for size in (1, 5, 20):
        starts = rng.integers(n, size=(1000, (n + size - 1) // size))
        indices = (starts[:, :, None] + np.arange(size)) % n
        means = r[indices.reshape(1000, -1)[:, :n]].mean(axis=1) * 1e4
        lo, hi = np.quantile(means, [0.025, 0.975])
        rows.append(
            {
                "Block": size,
                "Lower bp": lo,
                "Upper bp": hi,
                "Observed bp": r.mean() * 1e4,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
