r"""Can a frequent winner lose on average?

Is the manager’s win rate high enough to pay for the size of its misses?

Classify each arithmetic active return as a win, loss or tie. Reconcile the mean using unconditional positive and negative contributions.

Invent two +1 point wins and one −4 point loss. Compare win frequency with average active return.

This is a descriptive tally; overlapping exposures and time dependence prevent interpreting the win fraction as an independent success probability.

Theory
------
**Give wins and losses their actual size.** Multiply the mean win by the frequency of wins.
Add the mean signed loss times the frequency of losses. Ties count in the denominator and add
zero. The lab treats decimal return differences within 1e-12 as ties to prevent rounding
errors from creating wins.

A manager ahead twice by 1 point and behind once by 4 points wins two thirds of dates but averages −0.67 points. A hit-rate target alone rewards the wrong behavior here.
"""

import institutional_desk as d
import lab
import pandas as pd

CAPABILITY = ("yf.download + batting average", "Mean active pp", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    _, p, b = d.sleeves(frame)
    active = p - b
    a = 100 * active.mask(active.abs() <= d.RETURN_EPS, 0.0)
    return pd.DataFrame(
        [
            {
                "Window": "All intervals",
                "Dates": len(a),
                "Wins": a.gt(0).sum(),
                "Losses": a.lt(0).sum(),
                "Ties": a.eq(0).sum(),
                "Win rate %": 100 * a.gt(0).mean(),
                "Positive contribution pp": a.clip(lower=0).mean(),
                "Negative contribution pp": a.clip(upper=0).mean(),
                "Mean active pp": a.mean(),
            }
        ]
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
