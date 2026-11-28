"""Compare benchmark sensitivity on up and down days

Does QQQ have the same fitted market sensitivity on both sides of zero?

Read the saved adjusted closes for SPY, QQQ in date order.
Estimate each slope on its own SPY-sign subsample. Keep flat days visible and distinguish a slope from a ratio of mean returns.

Subtract 1 percentage point from every QQQ return on SPY down days. Which metric changes: the slope, the ratio of means, or both?

This is conditional descriptive exposure, not a hedge you could select using tomorrow’s return sign.

Theory
------
Downside beta fits a slope using only returns on dates when SPY fell. Both covariance and
market variance must be measured within that same subset. Using the all-day variance in the
denominator would confound sensitivity with the narrower range of market returns left after
filtering. A hedge can look responsive on all days but weak on down days; check the number of
down pairs and their dispersion before attributing that difference to a stable asymmetry.
Beta is not the ratio of mean returns. For example, if QQQ consistently earns
two times the SPY return minus one percentage point in the down subset, beta is
2 but the ratio of means exceeds 2 on that subset. A flat SPY day is neither
up nor down, but it is still an observation in the all-days fit. The classroom
audit withholds beta for fewer than three pairs or zero benchmark variance.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + downside beta",
    "Compare benchmark sensitivity on up and down days",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ")


def summarize(r):
    rows = []
    subsets = [("Down", r.SPY < 0), ("Up", r.SPY > 0), ("Flat", r.SPY == 0), ("All", r.SPY.notna())]
    for name, mask in subsets:
        d = r.loc[mask]
        v = d.SPY.var() if len(d) >= 2 else np.nan
        varied = d.SPY.nunique() > 1
        beta = d.QQQ.cov(d.SPY) / v if len(d) >= 3 and varied and v > 0 else np.nan
        market_mean = d.SPY.mean()
        asset_mean = d.QQQ.mean()
        rows.append({
            "Subset": name,
            "Pairs": len(d),
            "Beta": beta,
            "SPY daily SD %": 100 * np.sqrt(v),
            "SPY mean %": 100 * market_mean,
            "QQQ mean %": 100 * asset_mean,
            "Mean return ratio": asset_mean / market_mean if name in {"Down", "Up"} and len(d) else np.nan,
        })
    return pd.DataFrame(rows)


def explore(frame):
    return summarize(q.returns(frame))


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
