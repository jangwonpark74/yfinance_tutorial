"""Estimate empirical volatility-state transitions

How often does a high-volatility classification persist to the next observation?

Read the saved adjusted closes for SPY in date order.
Use an initial calibration median as a fixed threshold and count adjacent states in the later sample.

Use a shorter rolling volatility window. Does mechanical persistence change?

Adjacent rolling windows share observations; apparent state persistence need not imply a tradable regime.

Theory
------
Each transition row estimates a different conditional frequency: count transitions from that
row’s starting state into “High” and divide by all transitions out of that state. No observed
departures means no estimate. Successive 20-day volatility windows share 19 returns, so a
high-to-high transition can be common even without a lasting shift in the economic regime.
Freezing the threshold on earlier dates avoids another source of apparent persistence:
redefining “high” using future observations.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + state transitions",
    "Estimate empirical volatility-state transitions",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    r = q.returns(frame)["SPY"]
    vol = r.rolling(20).std().dropna()
    cut = len(vol) // 2
    threshold = vol.iloc[:cut].median()
    later = vol.iloc[cut:]
    state = pd.Series(np.where(later > threshold, "High", "Low"), index=later.index)
    counts = pd.crosstab(state.shift(), state).reindex(
        index=["Low", "High"], columns=["Low", "High"], fill_value=0
    )
    n = counts.sum(axis=1)
    return pd.DataFrame(
        {
            "Prior state": counts.index,
            "Transitions": n.to_numpy(),
            "Next high %": (100 * counts.High / n.where(n > 0)).to_numpy(),
            "Next low %": (100 * counts.Low / n.where(n > 0)).to_numpy(),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
