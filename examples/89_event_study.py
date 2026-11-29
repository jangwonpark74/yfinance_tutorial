"""Study non-overlapping selloff events

What followed unusually negative sessions without repeatedly counting the same recovery?

Read the saved adjusted closes for SPY in date order.
Require a negative return below the prior-window threshold. Retain only events with a complete five-session outcome, then apply the spacing rule.

Compare all completed triggers with those retained after spacing. Identify which late triggers lack an observed exit.

Shows the most recent completed qualifying events. Conditional outcomes are descriptive, not causal evidence of a rebound.

Theory
------
An event is defined relative to the market’s own recent history: a loss can be extreme in a
quiet window and ordinary in a volatile one. In a steadily rising window the historical
10th percentile can be positive. A +0.5% day below a +1% threshold is a relative weak day,
not a selloff. Require the trigger return to be strictly below both zero and the prior
threshold. The forward return starts at the close after the
trigger, so it includes neither the triggering fall nor an immediate bounce before that
entry. Skipping overlapping holding windows avoids counting one rebound several times. It
still leaves a conditional historical sample, not a control group showing that selloffs
caused the later returns.

The study waits until the previous event’s exit close before accepting another
trigger. The entry for that next event is one close later. This is deliberately
more conservative than merely forbidding shared holding returns. Count every
raw trigger first, then separate triggers with no observed exit from completed
ones that were excluded by spacing. Full-sample counts are repeated below even
when the output shows only the last 12 selected events.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = ("yf.download + event study", "Study non-overlapping selloff events", 3)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    p = q.prices(frame)["SPY"]
    r = p.pct_change(fill_method=None)
    threshold = r.shift().rolling(60).quantile(0.10)
    triggers = np.flatnonzero(r.lt(0) & r.lt(threshold))
    complete = triggers[triggers + 6 < len(p)]
    rows = []
    next_free = 0
    for t in complete:
        if t < next_free:
            continue
        move = p.iloc[t + 6] / p.iloc[t + 1] - 1
        rows.append({
            "Event": p.index[t],
            "Entry": p.index[t + 1],
            "Exit": p.index[t + 6],
            "Trigger %": 100 * r.iloc[t],
            "Prior threshold %": 100 * threshold.iloc[t],
            "Forward %": 100 * move,
        })
        next_free = t + 6
    if not rows:
        raise ValueError("no eligible completed selloff events")
    return pd.DataFrame(rows).assign(**{
        "Completed triggers": len(complete),
        "Retained after spacing": len(rows),
        "Excluded by spacing": len(complete) - len(rows),
        "Incomplete triggers": len(triggers) - len(complete),
    }).tail(12)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
