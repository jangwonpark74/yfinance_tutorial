"""Build a stateful breakout with separate exits

How does a breakout system remember its position between entry and exit events?

Read the saved adjusted closes for SPY in date order.
Compare today’s price with prior channels, then carry forward only explicit entry or exit decisions.

Compare the held position with a one-shot entry flag given the same two-close delay. Where does the simpler rule miss continued exposure?

These are binary research states, not order fills. False breakouts and execution costs are unmodeled.

Theory
------
Different entry and exit thresholds create memory. A close above the previous 20-close
maximum sets the state to invested; a close below the previous 10-close minimum clears it.
Between the boundaries yesterday’s state persists: the same close can mean “stay in” or “stay
out” depending on the path. The held column uses a still earlier decision because a known
signal and the return interval to which it is applied are separate events.

The one-shot control holds only when the delayed date had an entry-channel break,
not on later carry days. It uses the same delay, so any difference is due to memory,
not timing. Look for both the action on today’s close and the state that earned the
interval ending today. Equality with either channel is not a break. The ledger
shows the last 30 observed rows rather than lifetime signal counts.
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
    entry_break, exit_break = p.gt(hi), p.lt(lo)
    events.loc[entry_break] = 1.0
    events.loc[exit_break] = 0.0
    state = events.ffill().fillna(0.0)
    held = state.shift(2).fillna(0.0)
    one_shot = entry_break.shift(2, fill_value=False).astype(float)
    event = pd.Series("Carry", index=p.index)
    event.loc[hi.isna()] = "Entry warm-up"
    event.loc[entry_break] = "Entry-channel break"
    event.loc[exit_break] = "Exit-channel break"
    return (
        pd.DataFrame({
            "Decision": state,
            "Held for interval": held,
            "Close": p,
            "Prior entry high": hi,
            "Prior exit low": lo,
            "Close event": event,
            "One-shot held": one_shot,
            "Continued exposure missed": held.gt(one_shot),
            "Held decision close": p.index.to_series().shift(2),
        })
        .tail(30)
        .reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
