"""Build a stateful breakout with separate exits

How does a breakout system remember its position between entry and exit events?

Read the saved adjusted closes for SPY in date order.
Compare today’s price with prior channels, then carry forward only explicit entry or exit decisions.

Replace the state with just the entry boolean. How many days of an ongoing trend would disappear?

These are binary research states, not order fills. False breakouts and execution costs are unmodeled.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + breakout state",
    "Build a stateful breakout with separate exits",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    p = q.prices(frame)["SPY"]
    hi = p.shift().rolling(20).max()
    lo = p.shift().rolling(10).min()
    events = pd.Series(np.nan, index=p.index)
    events.loc[p.gt(hi)] = 1.0
    events.loc[p.lt(lo)] = 0.0
    state = events.ffill().fillna(0.0)
    held = state.shift(2).fillna(0.0)
    return (
        pd.DataFrame({"Decision": state, "Held for interval": held, "Close": p})
        .tail(30)
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
