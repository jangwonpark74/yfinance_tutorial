"""Standardize a move against a prior-only baseline

How unusual was today’s return relative to the preceding 20 observations?

Read the saved adjusted closes for SPY in date order.
Estimate the mean and sample scale on a lagged window before evaluating the current return.

Multiply only the last return by five. Which baseline columns must not change on that row?

A two-standard-deviation move does not imply a normal tail probability in financial data.

Theory
------
A prior-window z-score asks how unusual one daily return was on the scale that existed before
it occurred. If the previous mean were zero and the previous standard deviation 1.5%, today’s
−3% return would score −2. Including today in the reference could shift the mean down and
widen the scale, making the very shock being measured look less exceptional. A z-score has no
return units, and −2 is not a tail probability without a distributional model.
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
    z = (r - mu) / sd.where(sd > 0)
    return (
        pd.DataFrame(
            {
                "Return %": 100 * r,
                "Prior mean %": 100 * mu,
                "Prior SD %": 100 * sd,
                "Z score": z,
            }
        )
        .tail(20)
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
