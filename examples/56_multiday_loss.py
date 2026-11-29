r"""Measure the worst five-session holding period

How does an observed multi-session loss differ from a worst single day?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Evaluate five-interval compounded returns directly from matched price endpoints.

Compare all rolling windows with disjoint blocks anchored to the first close. Which drawdowns cross a block boundary?

Adjacent five-day windows overlap. Do not count them as independent stress events.

Theory
------
The worst five-session loss is a search over actual five-session paths, not five times the
worst day or the worst day times \(\sqrt5\). A sharp fall followed by a rebound can produce a smaller
five-day loss than five modest declines. Adjacent five-session windows share four daily
moves; many bad windows can therefore be evidence of one episode rather than many independent
stress events. Dates report the prices at both endpoints for the worst rolling window.

For the disjoint comparison, fix the first observed close as the anchor before
looking at outcomes. Compare closes 0 to 5, 5 to 10, and so on; the shared
endpoint does not duplicate a return. Discard any incomplete final block. A
stress episode can straddle two blocks and look less severe in this subset. Choosing
the anchor after seeing the worst loss defeats the comparison, and disjoint windows
are not necessarily statistically independent. Without an external calendar, the
code counts observed close-to-close intervals, not independently verified sessions.
"""

import lab
import quant_input as q

CAPABILITY = (
    "yf.download + multiday loss",
    "Measure the worst five-session holding period",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    p = q.prices(frame)
    if len(p) < 6:
        raise ValueError("need six observed closes for a five-interval comparison")
    r5 = p.pct_change(5, fill_method=None).iloc[5:]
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


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
