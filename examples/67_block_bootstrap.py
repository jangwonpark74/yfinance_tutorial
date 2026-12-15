r"""Bootstrap an interval for mean daily return

How precisely does one dependent history estimate SPY’s mean return?

Read the saved adjusted closes for SPY in date order.
Resample circular blocks of consecutive returns and compare quantiles of the resampled means.

Compare interval widths and available block counts. Would you report every setting on a short sample?

Circular wrapping joins the end to the beginning. The interval assumes the window is informative about a stable process.

Theory
------
**Resample consecutive days.** Draw a block of returns, append more blocks until you have a
new history and record its mean. Repeat to see how much those means vary. A block that reaches
the last observation continues from the beginning, so every date can serve as a starting
point.

Longer blocks retain more of the original order but give fewer pieces to draw in each new history.
The percentiles summarize uncertainty about the mean daily return under that resampling scheme. They
do not describe the range of individual returns you should expect next week.

The classroom reporting rule requires enough observed returns to contain at least
four complete blocks of the selected length. Count them as \(\left\lfloor\frac{n}{\ell}\right\rfloor\)
before allowing circular wrap or resampling. This is a coverage check, not a count
of independent blocks or a promise of valid 95% coverage. When it fails, keep the
same observed mean but leave the interval blank. In particular, wrapping a block
the length of the entire sample only rotates the tape and leaves its mean unchanged.
"""

import lab
import numpy as np
import pandas as pd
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
    observed = r.mean() * 1e4
    for size in (1, 5, 20):
        complete = n // size
        lo = hi = np.nan
        status = "Withheld: fewer than four complete blocks"
        if complete >= 4:
            starts = rng.integers(n, size=(1000, (n + size - 1) // size))
            indices = (starts[:, :, None] + np.arange(size)) % n
            means = r[indices.reshape(1000, -1)[:, :n]].mean(axis=1) * 1e4
            lo, hi = np.quantile(means, [0.025, 0.975])
            status = "Reported"
        rows.append(
            {
                "Block": size,
                "Lower bp": lo,
                "Upper bp": hi,
                "Observed bp": observed,
                "Width bp": hi - lo,
                "Complete blocks in sample": complete,
                "Status": status,
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
