"""Estimate empirical volatility-state transitions

How often does a high-volatility classification persist to the next observation?

Read the saved adjusted closes for SPY in date order.
Calibrate both window lengths on the same first 40 complete dates, then count adjacent states only in the later sample.

Compare five- and twenty-observation windows. Do the transition frequencies tell the same story?

Adjacent rolling windows share observations; apparent state persistence need not imply a tradable regime.

Theory
------
After a high-volatility day, how often was the next reading also high? Start with the days labeled
high that have a next observation; divide the number followed by high by that starting count. Repeat
separately for days labeled low. If no transition started in a group, there's no rate to estimate.

Two adjacent 20-day readings use 19 of the same returns. A single big move can keep the label high
on both dates without a new economic regime having begun. Set the high/low cutoff on earlier data
and keep it fixed, so later prices don't redefine the states you are counting.

The five- and twenty-observation windows share four and nineteen returns with
their respective next windows. Each has its own calibration median but both use
identical calibration and evaluation dates, with equality classified as Low. The
first 40 dates on which both estimates exist set the cutoff. Appending later data
does not relearn it. The calibration-to-evaluation boundary is not counted as a
transition; only pairs within the evaluation segment are counted. These are
observed return rows, not inferred missing exchange sessions.
"""

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + state transitions",
    "Estimate empirical volatility-state transitions",
    3,
)


def fetch():
    return q.adjusted("SPY")


CALIBRATION_DAYS = 40


def transitions(later, threshold):
    state = pd.Series(np.where(later > threshold, "High", "Low"), index=later.index)
    counts = pd.crosstab(state.shift(), state).reindex(
        index=["Low", "High"], columns=["Low", "High"], fill_value=0
    )
    n = counts.sum(axis=1)
    return n, 100 * counts.High / n.where(n > 0), 100 * counts.Low / n.where(n > 0)


def explore(frame):
    r = q.returns(frame)["SPY"]
    vol = pd.DataFrame({20: r.rolling(20).std(), 5: r.rolling(5).std()}).dropna()
    if len(vol) < CALIBRATION_DAYS + 2:
        raise ValueError(
            "need 40 calibration estimates and two later estimates on common dates"
        )
    calibration, later = vol.iloc[:CALIBRATION_DAYS], vol.iloc[CALIBRATION_DAYS:]
    threshold = calibration.median()
    n20, high20, low20 = transitions(later[20], threshold[20])
    n5, high5, low5 = transitions(later[5], threshold[5])
    return pd.DataFrame(
        {
            "Prior state": n20.index,
            "Transitions": n20.to_numpy(),
            "Next high %": high20.to_numpy(),
            "Next low %": low20.to_numpy(),
            "5-observation transitions": n5.to_numpy(),
            "5-observation next high %": high5.to_numpy(),
            "5-observation next low %": low5.to_numpy(),
            "20-observation threshold %": 100 * threshold[20],
            "5-observation threshold %": 100 * threshold[5],
            "Calibration end": calibration.index[-1],
            "Evaluation start": later.index[0],
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
