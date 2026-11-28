"""Purge labels that cross a validation boundary

Which apparently historical observations already contain outcomes from a test period?

Read the saved adjusted closes for SPY in date order.
Construct forward labels with explicit start and end dates; exclude training signals whose outcomes reach the first test signal date.

Switch the strict end-date comparison to inclusive and identify the one boundary observation you have admitted.

This is a boundary audit, not a model performance estimate. Additional embargo rules depend on the feature and sampling process.

Theory
------
A supervised row has two clocks: the date of its inputs and the date when its target becomes
knowable. For a five-session label starting three sessions before the test boundary, the
ending price lies two sessions inside the test period. An early feature date does not make
that target safe to train on. This lab also excludes labels ending exactly at the boundary.
Purging prevents this particular leakage; it does not make overlapping rows within the
training set independent.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + purged labels",
    "Purge labels that cross a validation boundary",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    p = q.prices(frame)["SPY"]
    dates = p.index.to_series()
    boundary = p.index[len(p) // 2]
    rows = []
    for h in (1, 5, 21, 63):
        labels = pd.DataFrame(
            {"End": dates.shift(-h), "Outcome": p.shift(-h) / p - 1}
        ).dropna()
        candidates = labels.loc[labels.index < boundary]
        keep = candidates.End < boundary
        rows.append(
            {
                "Horizon": h,
                "First test date": boundary,
                "Naive count": len(candidates),
                "Safe count": int(keep.sum()),
                "Purged": int((~keep).sum()),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
