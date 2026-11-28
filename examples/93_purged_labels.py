"""Purge labels that cross a validation boundary

Which apparently historical observations already contain outcomes from a test period?

Read the saved adjusted closes for SPY in date order.
Trace forward labels from each pre-test signal. Separate outcomes ending at the boundary, outcomes ending after it, and labels still unavailable at the sample end.

Compare strict timing with inclusive timing, then truncate the tape. Which boundary labels move, and which outcomes are still unavailable?

This is a boundary audit, not a model performance estimate. Additional embargo rules depend on the feature and sampling process.

Theory
------
A supervised row has two clocks: the date of its inputs and the date when its target becomes
knowable. For a five-session label starting three sessions before the test boundary, the
ending price lies two sessions inside the test period. An early feature date does not make
that target safe to train on. This lab also excludes labels ending exactly at the boundary.
Purging prevents this particular leakage; it does not make overlapping rows within the
training set independent.
A short tape can end before some outcomes exist. Keep these pre-test signal dates
in the candidate count but report their unavailable labels apart from observed
labels that reach or cross the boundary. Only the latter enter the purged count.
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
    if len(p) < 2:
        raise ValueError("need at least one observed session on each side of the boundary")
    dates = p.index.to_series()
    boundary = p.index[len(p) // 2]
    rows = []
    for h in (1, 5, 21, 63):
        ends = dates.shift(-h).loc[dates.index < boundary]
        known = ends.notna()
        before = known & (ends < boundary)
        at = known & (ends == boundary)
        after = known & (ends > boundary)
        rows.append(
            {
                "Horizon": h,
                "First test date": boundary,
                "Candidate signals": len(ends),
                "Safe count": int(before.sum()),
                "At boundary": int(at.sum()),
                "Beyond boundary": int(after.sum()),
                "Purged": int((at | after).sum()),
                "Unavailable label": int((~known).sum()),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
