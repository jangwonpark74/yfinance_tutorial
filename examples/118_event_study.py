"""Study non-overlapping selloff events

What followed unusually negative sessions without repeatedly counting the same recovery?

Read the saved adjusted closes for SPY in date order.
Require a negative return below the prior-window threshold. Retain only events with a complete five-session outcome, then apply the spacing rule.

Compare all completed triggers with those retained after spacing. Use --completion-case to compare no selloff, a trigger still awaiting an exit, and the same trigger after a complete holding window.

Exports all completed events retained by the spacing rule, or a counts-only row when none can be scored. Conditional outcomes are descriptive, not causal evidence of a rebound.

Theory
------
First decide what counts as a selloff without looking ahead. A weak day relative to recent history
isn't necessarily a loss: if the earlier 10th percentile was +1%, a +0.5% day is below it but the
investor still made money. This lab requires an actual negative return that is also strictly below
the earlier cutoff.

Start measuring the outcome at the close of the session after the selloff, not at the close that
triggered the signal. That leaves out both the drop that selected the event and any bounce before
the assumed entry. Don't reuse overlapping holding periods to count the same rebound several times.
Even then you're describing what followed selected events, not proving the drops caused a recovery.

The study waits until the previous event’s exit close before accepting another
trigger. The entry for that next event is one close later. This is deliberately
more conservative than merely forbidding shared holding returns. Count every
raw trigger first, then separate triggers with no observed exit from completed
ones that were excluded by spacing. Use --csv to see every retained event, including the earliest;
the number of dated rows must reconcile to the retained count, not to the size of a screen preview.

In the offline completion case, a flat tape produces no trigger. A separate tape
ends on a drop from 100 to 90: one trigger, no exit, and no reported forward
return. Extend that same tape with six observed closes. The first is 99, which is
the delayed entry mark; the exit is 103.95, leaving a 5% outcome. The preceding
bounce from 90 to 99 is not earned. A counts-only row leaves dates and returns
blank; it is not an event with zero return. These are changes to the observation
cutoff of a fictional tape, not a claim that incomplete outcomes resolve favorably.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download + event study", "Study non-overlapping selloff events", 3)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    p = q.prices(frame)["SPY"]
    if len(p) < 62:
        raise ValueError("need 60 prior returns and at least one eligible trigger date")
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
        rows.append(
            {
                "Event": p.index[t],
                "Entry": p.index[t + 1],
                "Exit": p.index[t + 6],
                "Trigger %": 100 * r.iloc[t],
                "Prior threshold %": 100 * threshold.iloc[t],
                "Forward %": 100 * move,
            }
        )
        next_free = t + 6
    detail = ["Event", "Entry", "Exit", "Trigger %", "Prior threshold %", "Forward %"]
    return pd.DataFrame(rows or [dict.fromkeys(detail, np.nan)], columns=detail).assign(
        **{
            "Completed triggers": len(complete),
            "Retained after spacing": len(rows),
            "Excluded by spacing": len(complete) - len(rows),
            "Incomplete triggers": len(triggers) - len(complete),
        }
    )


def completion_case():
    def replay(values):
        dates = pd.bdate_range("2025-01-02", periods=len(values)).strftime("%Y-%m-%d")
        return explore(pd.DataFrame({"Date": dates, "SPY": values}))

    flat = [100.0] * 61
    trigger = [*flat, 90.0]
    complete = [*trigger, *([99.0] * 5), 103.95]
    return pd.concat(
        [
            replay([*flat, 100.0]).assign(Cutoff="No selloff"),
            replay(trigger).assign(Cutoff="Trigger close"),
            replay(complete).assign(Cutoff="Exit observed"),
        ],
        ignore_index=True,
    )[
        [
            "Cutoff",
            "Completed triggers",
            "Retained after spacing",
            "Incomplete triggers",
            "Trigger %",
            "Forward %",
        ]
    ]


if __name__ == "__main__":
    if sys.argv[1:] == ["--completion-case"]:
        print(
            "Original synthetic teaching data | forward return starts at the next observed close"
        )
        print(completion_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
