"""Standardize a move against a prior-only baseline

How unusual was today’s return relative to the preceding 20 observations?

Read the saved adjusted closes for SPY in date order.
Estimate the mean and sample scale before evaluating the current return. Compare with a window of
the same size that includes the observation being scored.

Multiply only the last return by five. Verify that the prior baseline is unchanged and compare how
the two scores respond.

Neither score is a tail probability. The prior-only score is known after the current return is observed,
not before it.

Theory
------
A prior-window z-score asks how unusual one daily return was on the scale that existed before
it occurred. If the previous mean were zero and the previous standard deviation 1.5%, today’s
−3% return would score −2. Including today in the reference could shift the mean down and
widen the scale, making the very shock being measured look less exceptional. Both windows use
20 observed returns and sample standard deviation (ddof=1). The self-included comparison
drops the oldest prior return, not an extra observation, so the difference is not a change in
sample size. It is a descriptive comparison, not a surprise against a pre-existing baseline.

For ten prior moves of +6.25% and ten of −6.25%, a new −50% move scores about −7.80
against the prior 20 but only about −3.70 when scored against the window containing itself
(if the oldest prior move was +6.25%). The prior reference end identifies the last return
used in that baseline, not an exchange-calendar completeness check. A zero-scale baseline
leaves its score blank; during warm-up, the comparison is also blank so the scores share
the same warm-up.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + prior zscore",
    "Standardize a move against a prior-only baseline",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    r = q.returns(frame)["SPY"]
    past = r.shift(1).rolling(20)
    mu = past.mean()
    sd = past.std()
    z = (r - mu) / sd.where(past.max().gt(past.min()) & sd.gt(0))
    included = r.rolling(20)
    included_sd = included.std()
    self_included = (r - included.mean()) / included_sd.where(
        mu.notna() & included.max().gt(included.min()) & included_sd.gt(0)
    )
    prior_end = r.index.to_series().shift(1).where(mu.notna())
    return (
        pd.DataFrame(
            {
                "Return %": 100 * r,
                "Prior reference end": prior_end,
                "Prior mean %": 100 * mu,
                "Prior SD %": 100 * sd,
                "Z score": z,
                "Self-included z score": self_included,
            }
        )
        .tail(20)
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
