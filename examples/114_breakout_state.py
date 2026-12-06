"""Build a stateful breakout with separate exits

How does a breakout system remember its position between entry and exit events?

Read the saved adjusted closes for SPY in date order.
Compare today’s price with prior channels, then carry forward only explicit entry or exit decisions.

Compare the held position with a one-shot entry flag given the same two-close delay. Where does the simpler rule miss continued exposure? Run --memory-case to see two paths finish at the same price and channels, but with different positions.

These are binary research states, not order fills. False breakouts and execution costs are unmodeled.

Theory
------
Ask someone whether they own the fund, not just where it closed today. A close above the previous
20-close high tells this rule to get in. A close below the previous 10-close low tells it to get
out. Between those levels it does nothing: an investor who was in stays in, and one who was out
stays out. That memory is the difference between a position and a one-day signal. The held column
applies the earlier decision on the lesson's delayed trade schedule; a new signal can't earn a move
that already happened.

The one-shot control holds only when the delayed date had an entry-channel break,
not on later carry days. It uses the same delay, so any difference is due to memory,
not timing. Look for both the action on today’s close and the state that earned the
interval ending today. Equality with either channel is not a break. The ledger
shows the last 30 observed rows rather than lifetime signal counts.

In the synthetic --memory-case, a $110 close breaks above a $100 ceiling in one
path, but not above a $120 ceiling in the other. Both paths then follow the same
prices and end at $109.50, with the same $109 and $110 channel bounds. Neither
path breaks a channel at the final close. The first path stays invested and the
second stays in cash: today's price and channels alone do not tell you the state.
"""

import sys

import lab
import numpy as np
import pandas as pd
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
        pd.DataFrame(
            {
                "Decision": state,
                "Held for interval": held,
                "Close": p,
                "Prior entry high": hi,
                "Prior exit low": lo,
                "Close event": event,
                "One-shot held": one_shot,
                "Continued exposure missed": held.gt(one_shot),
                "Held decision close": p.index.to_series().shift(2),
            }
        )
        .tail(30)
        .reset_index()
    )


def memory_case():
    """Compare two different histories with identical final prices and channels."""
    shared_prices = [110] + [109, 110] * 11 + [109.50]
    dates = pd.bdate_range("2025-01-02", periods=20 + len(shared_prices)).strftime(
        "%Y-%m-%d"
    )
    rows = []
    for first_close in (100, 120):
        prices = [first_close] + [100] * 19 + shared_prices
        ledger = explore(pd.DataFrame({"Date": dates, "SPY": prices}))
        at_break = ledger.loc[ledger["Date"].eq(dates[20])].iloc[0]
        last = ledger.iloc[-1]
        rows.append(
            {
                "Initial ceiling": at_break["Prior entry high"],
                "Broke out at 110": at_break["Close event"] == "Entry-channel break",
                "Final close": last["Close"],
                "Final entry ceiling": last["Prior entry high"],
                "Final exit floor": last["Prior exit low"],
                "Final close event": last["Close event"],
                "Final decision": "Invested" if last["Decision"] else "Cash",
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--memory-case"]:
        print("Original synthetic teaching data | identical recent prices")
        print(memory_case().to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
