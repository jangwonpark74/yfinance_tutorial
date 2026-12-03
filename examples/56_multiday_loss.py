r"""Measure the worst five-session holding period

How does an observed multi-session loss differ from a worst single day?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Evaluate five-interval compounded returns directly from matched price endpoints.

Compare all rolling windows with disjoint blocks anchored to the first close. Which drawdowns cross a block boundary?

Adjacent five-day windows overlap. Do not count them as independent stress events.

Theory
------
If you held for five sessions, what loss would you actually have lived through? Compare the price at
the end of each five-session stretch with its starting price. A plunge followed by a rebound can
lose less over the full stretch than five small declines. Neither five times the worst daily loss
nor the worst daily loss times \(\sqrt5\) answers that question.

Move the starting date by just one session and four daily moves stay in the window. Several terrible
five-session results can all trace back to one selloff. Use the two endpoint dates in the output to
locate it.

For the disjoint comparison, fix the first observed close as the anchor before
looking at outcomes. Compare closes 0 to 5, 5 to 10, and so on; the shared
endpoint does not duplicate a return. Discard any incomplete final block. A
stress episode can straddle two blocks and look less severe in this subset. Choosing
the anchor after seeing the worst loss defeats the comparison, and disjoint windows
are not necessarily statistically independent. Without an external calendar, the
code counts observed close-to-close intervals, not independently verified sessions.

**Worked case: one selloff crosses a block boundary.** Run `--boundary-case` with eleven
synthetic closes, numbered 0 through 10. The price stays at 100 through close 3,
then drops 10% at each of closes 4, 5, and 6 and stays flat thereafter. The
predeclared disjoint blocks 0 to 5 and 5 to 10 split those losses. Their returns
are −19% and −10%. Three rolling windows (1 to 6, 2 to 7, and 3 to 8) each
capture all three drops, so each loses 27.1%.

\[
R_{s,s+5}=\frac{P_{s+5}}{P_s}-1
         =\prod_{j=1}^{5}(1+r_{s+j})-1 .
\]

Both summaries are correct for their window choices. A block boundary can
hide the full compounded loss, but three overlapping windows do not establish
three distinct stress episodes. Use a predeclared block anchor when comparing
disjoint summaries, and inspect the dated path to interpret repeated losses.
"""

import sys

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + multiday loss",
    "Measure the worst five-session holding period",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def rolling_five(p):
    return p.pct_change(5, fill_method=None).iloc[5:]


def explore(frame):
    p = q.prices(frame)
    if len(p) < 6:
        raise ValueError("need six observed closes for a five-interval comparison")
    r5 = rolling_five(p)
    disjoint = r5.iloc[::5]
    start_by_end = dict(zip(p.index[5:], p.index[:-5]))
    rolling_end = r5.idxmin()
    r1 = p.pct_change(fill_method=None).iloc[1:]
    return q.by_asset(
        {
            "Worst day %": 100 * r1.min(),
            "Worst five %": 100 * r5.min(),
            "Five-day end": rolling_end,
            "Five-day start": rolling_end.map(start_by_end),
            "Worst disjoint five %": 100 * disjoint.min(),
            "Disjoint worst end": disjoint.idxmin(),
            "Rolling windows": len(r5),
            "Disjoint blocks": len(disjoint),
        }
    )


def boundary_case():
    closes = pd.Series([100] * 4 + [90, 81] + [72.9] * 5)
    returns = rolling_five(closes)
    return pd.DataFrame(
        {
            "Start close": returns.index - 5,
            "End close": returns.index,
            "Five-interval return %": 100 * returns,
            "Disjoint from close 0": (returns.index % 5) == 0,
        }
    ).reset_index(drop=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--boundary-case"]:
        print("Original synthetic data: one selloff straddles two fixed blocks.")
        print(
            boundary_case().to_string(
                index=False, float_format=lambda value: f"{value:.2f}"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
