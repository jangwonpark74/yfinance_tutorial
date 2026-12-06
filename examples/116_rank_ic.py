"""Evaluate a signal with cross-sectional rank IC

Do trailing cross-sectional ranks agree with subsequent return ranks?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
At every complete disjoint evaluation anchor, compare 21-session trailing rankings with five-session forward rankings after a one-close delay. Export the full dated ledger with --csv rather than averaging just the screen preview.

Compare the valid forward ranking with an intentionally early-start label. Can using the signal close flip the IC sign?

Four names yield a coarse, noisy IC; cross-asset ranks are not an investable long-short portfolio.

Theory
------
A ranking can be perfect even when every fund loses money. If the top pick loses least and the
bottom pick loses most, the order was right, not profitable. Rank information coefficient (rank IC)
compares the signal order across funds on one date with the order of their later returns. A strictly
increasing transformation changes the numbers on the signals but not their order or this score.

The later return starts at the next observed close, when the comparison assumes entry. A signal gets
no credit for correctly ordering a move that had already happened before then.

The invalid comparison starts the forward return at the signal close instead of the
next close. It keeps the same exit and score but includes one extra, pre-entry
interval. This can change or even reverse the ordering. The median valid forward
return describes the cross-section’s direction, not signal accuracy. Report at least
three paired names and withhold IC when all scores or all outcomes are tied.

For a separate sector case, run python examples/116_rank_ic.py --sector-case.
The six fictional names and sector labels are frozen at one signal close; every
name uses the same five-interval return after delayed entry. One sector has higher
scores and returns across the board, producing pooled IC +0.542857. But within
each sector IC is −1 and high-minus-low return is −2 percentage points. These
are two descriptions of the same names, not separate trading simulations. An
undersized group or one with entirely tied scores or outcomes has no reported IC.
If a score or forward return is missing, stop rather than silently rank fewer
names than the frozen roster reports.
"""

import sys

import lab
import numpy as np
import pandas as pd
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
    return pd.DataFrame(rows)


def sector_fixture():
    """Invented point-in-time membership and scores, with matched forward labels."""
    return pd.DataFrame(
        {
            "Asset": ["A1", "A2", "A3", "B1", "B2", "B3"],
            "Sector": ["Sector A"] * 3 + ["Sector B"] * 3,
            "Score": [1, 2, 3, 4, 5, 6],
            "Forward %": [-1, -2, -3, 3, 2, 1],
        }
    )


def sector_audit(frame):
    if not frame["Asset"].is_unique or frame[["Asset", "Sector"]].isna().any().any():
        raise ValueError("need one sector per paired asset")
    paired = np.isfinite(frame[["Score", "Forward %"]]).fillna(False)
    if not paired.all().all():
        raise ValueError("need every frozen asset’s score and outcome")

    def measure(scope, rows):
        score, forward = rows["Score"], rows["Forward %"]
        value = rank_ic(score, forward)
        if len(rows) < 3:
            status = "Withheld: fewer than three names"
        elif np.isnan(value):
            status = "Withheld: all scores or outcomes tied"
        else:
            status = "Reported"
        spread = np.nan
        if len(rows) >= 3 and score.nunique() > 1:
            spread = (
                forward[score.eq(score.max())].mean()
                - forward[score.eq(score.min())].mean()
            )
        return {
            "Scope": scope,
            "Paired names": len(rows),
            "Rank IC": value,
            "Top less bottom pp": spread,
            "IC status": status,
        }

    return pd.DataFrame(
        [
            measure("Pooled", frame),
            *(
                measure(name, group)
                for name, group in frame.groupby("Sector", sort=True)
            ),
        ]
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--sector-case"]:
        print("Original synthetic teaching data")
        print(
            "Frozen labels and scores: 2025-03-03 close; entry 2025-03-04; exit 2025-03-11."
        )
        print(
            sector_audit(sector_fixture()).to_string(
                index=False, float_format="{:.6f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
