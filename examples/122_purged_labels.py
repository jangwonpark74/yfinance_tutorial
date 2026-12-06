"""Purge labels that cross a validation boundary

Which apparently historical observations already contain outcomes from a test period?

Read the saved adjusted closes for SPY in date order.
Trace forward labels from each pre-test signal. Separate outcomes ending at the boundary, outcomes ending after it, and labels still unavailable at the sample end.

Compare strict timing with inclusive timing, then truncate the tape. Which boundary labels move, and which outcomes are still unavailable?

This is a boundary audit, not a model performance estimate. Additional embargo rules depend on the feature and sampling process.

Theory
------
Put two dates on each training example: when the inputs were visible and when the answer was known.
A signal three sessions before a test begins may look safely old. But if its answer is the return
over the next five sessions, you need a price two sessions into the test to calculate it. Training
on that row would let you peek.

Remove, or purge, training rows whose answers end on or after the boundary. Purging fixes that
timing error. It does not stop neighboring rows inside the training set from sharing several of the
same returns.

A short tape can end before some outcomes exist. Keep these pre-test signal dates in the candidate
count but report their unavailable labels apart from observed labels that reach or cross the
boundary. Only the latter enter the purged count.

Timing is a separate check from whether the data can identify the label at all.
Run python examples/122_purged_labels.py --first-touch-case for an invented example.
With an entry at 100, a target at 102 and a stop at 98, two tapes go through
103 and 97 in opposite order. Both bars have the same open, high, low and close.
An OHLC-only audit must mark the first crossing ambiguous, even after the bar
closes. A later bar cannot resolve the earlier order. A single touch is identifiable;
a complete no-touch horizon expires, while a truncated horizon is pending.
A blank high is not evidence that the target was missed: if the same bar
reached the stop, the target might still have been hit first. Reject an
incomplete bar before using it to assign a label.
The case tracks observed crossings, not fills, and makes no claim about unobserved prices.
"""

import sys
from math import isfinite

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + purged labels",
    "Purge labels that cross a validation boundary",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    p = q.prices(frame)["SPY"]
    if len(p) < 2:
        raise ValueError(
            "need at least one observed session on each side of the boundary"
        )
    dates = p.index.to_series()
    boundary = p.index[len(p) // 2]
    rows = []
    for h in (1, 5, 21, 63):
        ends = dates.shift(-h).loc[dates.index < boundary]
        known = ends.notna()
        before = known & (ends < boundary)
        at = known & (ends == boundary)
        after = known & (ends > boundary)
        rows.append(
            {
                "Horizon": h,
                "First test date": boundary,
                "Candidate signals": len(ends),
                "Safe count": int(before.sum()),
                "At boundary": int(at.sum()),
                "Beyond boundary": int(after.sum()),
                "Purged": int((at | after).sum()),
                "Unavailable label": int((~known).sum()),
            }
        )
    return pd.DataFrame(rows)


def crossing(price, stop, target):
    if price >= target:
        return "target first"
    if price <= stop:
        return "stop first"
    return None


def ohlc(ordered_prices):
    return (
        ordered_prices[0],
        max(ordered_prices),
        min(ordered_prices),
        ordered_prices[-1],
    )


def valid_price(price):
    try:
        return isfinite(price) and price > 0
    except TypeError:
        return False


def first_touch(bars, stop, target, deadline, *, ordered=False):
    """Classify a contiguous prefix of complete bars, starting at entry.

    A deadline is a count of scheduled whole bars. The example supplies a
    known contiguous prefix; missing bars inside a real tape need separate
    validation. Reject invalid prices needed to determine the label.
    Returns the label and one-based resolving bar, if any.
    """
    if (
        not (valid_price(stop) and valid_price(target) and stop < target)
        or deadline < 1
    ):
        raise ValueError("need ordered barriers and a positive bar deadline")
    for number, bar in enumerate(bars[:deadline], 1):
        if ordered:
            if len(bar) == 0:
                raise ValueError(f"bar {number}: no ordered observations")
            for price in bar:
                if not valid_price(price):
                    raise ValueError(f"bar {number}: invalid ordered price")
                result = crossing(price, stop, target)
                if result:
                    return result, number
            continue
        opened, high, low, closed = bar
        if (
            not all(map(valid_price, bar))
            or not low <= min(opened, closed) <= max(opened, closed) <= high
        ):
            raise ValueError(f"bar {number}: need complete, consistent OHLC")
        result = crossing(opened, stop, target)
        if result is None:
            up, down = high >= target, low <= stop
            if up and down:
                result = "ambiguous"
            elif up or down:
                result = "target first" if up else "stop first"
        if result:
            return result, number
    return ("expired", deadline) if len(bars) >= deadline else ("pending", None)


def first_touch_case():
    cases = (
        ("Target then stop", ((100, 103, 97, 101), (101, 104, 101))),
        ("Stop then target", ((100, 97, 103, 101), (101, 104, 101))),
        ("One touch at target", ((100, 102, 99, 101),)),
        ("No touch by deadline", ((100, 101, 99, 100), (100, 101, 100))),
        ("Truncated no-touch", ((100, 101, 99, 100),)),
    )
    print("Original synthetic teaching data | stop 98, target 102, deadline 2 bars")
    print("Case | First bar O/H/L/C | Bar-only label | Ordered label")
    for name, path in cases:
        bars = tuple(map(ohlc, path))
        labels = first_touch(bars, 98, 102, 2), first_touch(
            path, 98, 102, 2, ordered=True
        )
        bar_label, tape_label = (
            label if n is None else f"{label} at bar {n}" for label, n in labels
        )
        print(f"{name} | {'/'.join(map(str, bars[0]))} | {bar_label} | {tape_label}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--first-touch-case"]:
        first_touch_case()
    else:
        lab.run(__file__, fetch, explore)
