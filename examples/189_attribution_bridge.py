r"""Reconcile the manager’s active return

Can two attribution reports disagree about selection while agreeing to the last dollar?

Compare three effects with a two-effect convention that folds interaction into selection. Reconcile to observed daily active return.

Compute selection with manager weights instead. Which two columns of the three-effect report does that replace?

The identity holds for the specified start weights, common dates and exhaustive sleeves. It is an accounting check, not causal identification.

Theory
------
Expand each manager weight into benchmark weight plus active weight, and each manager sleeve return into benchmark return plus within-sleeve difference. Three terms remain after subtracting policy return. Combining the last two changes the labels, not the total.

If allocation is +1 point, selection −0.5 and interaction +0.2, the three-effect total is +0.7. The two-effect report shows +1 and −0.3. Adding interaction again would double-count it.
"""

import institutional_desk as d
import lab

CAPABILITY = ("yf.download + attribution residual", "Active pp", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    a, s, i, p, b = d.effects(frame)
    return d.rows(
        {
            "Allocation pp": 100 * a,
            "Policy-weight selection pp": 100 * s,
            "Interaction pp": 100 * i,
            "Manager-weight selection pp": 100 * (s + i),
            "Active pp": 100 * (p - b),
            "Residual pp": 100 * ((p - b) - (a + s + i)),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
