"""Study non-overlapping selloff events

What followed unusually negative sessions without repeatedly counting the same recovery?

Read the saved adjusted closes for SPY in date order.
Trigger on a prior-window downside threshold and admit only events with a complete, non-overlapping five-session outcome.

Remove the spacing rule and compare event counts; why would treating all outcomes as independent be misleading?

Shows the most recent completed qualifying events. Conditional outcomes are descriptive, not causal evidence of a rebound.

Theory
------
An event is defined relative to the market’s own recent history: a loss can be extreme in a
quiet window and ordinary in a volatile one. The forward return starts at the close after the
trigger, so it includes neither the triggering fall nor an immediate bounce before that
entry. Skipping overlapping holding windows avoids counting one rebound several times. It
still leaves a conditional historical sample, not a control group showing that selloffs
caused the later returns.
"""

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
    rows = []
    next_free = 0
    for t in range(61, len(p) - 6):
        if t >= next_free and r.iloc[t] < threshold.iloc[t]:
            move = p.iloc[t + 6] / p.iloc[t + 1] - 1
            rows.append(
                {
                    "Event": p.index[t],
                    "Exit": p.index[t + 6],
                    "Trigger %": 100 * r.iloc[t],
                    "Forward %": 100 * move,
                }
            )
            next_free = t + 6
    if not rows:
        raise ValueError("no eligible completed selloff events")
    return pd.DataFrame(rows).tail(12)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
