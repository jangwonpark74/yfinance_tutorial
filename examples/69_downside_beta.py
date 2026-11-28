"""Compare benchmark sensitivity on up and down days

Does QQQ have the same fitted market sensitivity on both sides of zero?

Read the saved adjusted closes for SPY, QQQ in date order.
Estimate each slope within its own SPY-sign subsample and retain the pair count.

Compare a median split with the zero-return split. Which question changes?

This is conditional descriptive exposure, not a hedge you could select using tomorrow’s return sign.

Theory
------
Downside beta fits a slope using only returns on dates when SPY fell. Both covariance and
market variance must be measured within that same subset. Using the all-day variance in the
denominator would confound sensitivity with the narrower range of market returns left after
filtering. A hedge can look responsive on all days but weak on down days; check the number of
down pairs and their dispersion before attributing that difference to a stable asymmetry.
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


def explore(frame):
    r = q.returns(frame)
    rows = []
    for name, mask in [("Down", r.SPY < 0), ("Up", r.SPY > 0), ("All", r.SPY.notna())]:
        d = r.loc[mask]
        v = d.SPY.var()
        beta = d.QQQ.cov(d.SPY) / v if v > 0 else np.nan
        rows.append({"Subset": name, "Pairs": len(d), "Beta": beta})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
