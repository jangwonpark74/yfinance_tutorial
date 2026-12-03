r"""Measure persistent drawdown with the Ulcer Index

Can two assets with similar worst losses differ in how much time they spend near the bottom?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Measure drawdowns at every observed date. Reconcile their root mean square to time underwater and depth on underwater dates.

Extend a trough with repeated unchanged prices. Which changes: time underwater, depth conditional on being underwater, or both?

Depths are positive magnitudes and use peaks seen within this sample only.

Theory
------
Imagine two investors who each see a 10% drawdown. One is back at the peak by the next observation.
The other stays 10% below for three observations. The worst loss looks the same, but their
experience differs. The Ulcer Index squares each observed drawdown, averages over all dates
(including dates at the peak), then takes the square root. Across four dates, depths of 0%, 10%, 0%,
0% give 5%; depths of 0%, 10%, 10%, 10% give about 8.66%. A long wait or a deep fall lifts the
index; daily return volatility measures something else.

The overall root-mean-square drawdown equals the underwater-only RMS depth times the square root of
the fraction of observed dates underwater. The two sample paths both have a 10% RMS depth on
underwater dates, but the fractions are \(\tfrac14\text{ and }\tfrac34\). A path always at its peak
has index 0 and no conditional depth estimate. Fractions count observed marks, not elapsed calendar
time.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + ulcer index",
    "Measure persistent drawdown with the Ulcer Index",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    p = q.prices(frame)
    depth = 100 * (1 - p / p.cummax())
    underwater = depth.gt(0)
    squared = depth.pow(2)
    return q.by_asset(
        {
            "Ulcer index %": np.sqrt(squared.mean()),
            "Max depth %": depth.max(),
            "Observed marks": len(depth),
            "Underwater marks": underwater.sum(),
            "Underwater %": 100 * underwater.mean(),
            "Underwater RMS depth %": np.sqrt(squared.where(underwater).mean()),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
