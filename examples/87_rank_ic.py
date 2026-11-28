"""Evaluate a signal with cross-sectional rank IC

Do trailing cross-sectional ranks agree with subsequent return ranks?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
At disjoint evaluation anchors, compare 21-session trailing rankings with five-session forward rankings after a one-close delay.

Compare the valid forward ranking with an intentionally early-start label. Can using the signal close flip the IC sign?

Four names yield a coarse, noisy IC; cross-asset ranks are not an investable long-short portfolio.

Theory
------
Rank IC correlates two orderings across assets on the same signal date. Any strictly
increasing transformation of the signal leaves its ranks and hence the IC unchanged, even if
it changes the displayed forecast magnitudes. If every asset later loses money in the
predicted order, the IC can still be +1. The forward ranking begins at the next observed
close, so correctly ranking a move that happened before entry earns no credit here.

The invalid comparison starts the forward return at the signal close instead of the
next close. It keeps the same exit and score but includes one extra, pre-entry
interval. This can change or even reverse the ordering. The median valid forward
return describes the cross-section’s direction, not signal accuracy. Report at least
three paired names and withhold IC when all scores or all outcomes are tied.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + rank ic",
    "Evaluate a signal with cross-sectional rank IC",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def rank_ic(signal, outcome):
    if len(signal) < 3 or signal.nunique() < 2 or outcome.nunique() < 2:
        return np.nan
    return signal.rank(method="average").corr(outcome.rank(method="average"))


def explore(frame):
    p = q.prices(frame)
    if len(p) < 28:
        raise ValueError("need 28 closes for a complete delayed score window")
    rows = []
    for t in range(21, len(p) - 6, 6):
        signal = p.iloc[t] / p.iloc[t - 21] - 1
        future = p.iloc[t + 6] / p.iloc[t + 1] - 1
        premature = p.iloc[t + 6] / p.iloc[t] - 1
        rows.append(
            {
                "Signal date": p.index[t],
                "Entry": p.index[t + 1],
                "Exit": p.index[t + 6],
                "Rank IC": rank_ic(signal, future),
                "Invalid early-start IC": rank_ic(signal, premature),
                "Paired assets": len(signal),
                "Median forward %": 100 * future.median(),
            }
        )
    return pd.DataFrame(rows).tail(24)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
