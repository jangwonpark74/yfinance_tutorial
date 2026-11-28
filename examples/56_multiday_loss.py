"""Measure the worst five-session holding period

How does an observed multi-session loss differ from a worst single day?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Evaluate five-interval compounded returns directly from matched price endpoints.

Recompute using disjoint five-day windows. Why can the worst loss become smaller?

Adjacent five-day windows overlap. Do not count them as independent stress events.

Theory
------
The worst five-session loss is a search over actual five-session paths, not five times the
worst day or the worst day times √5. A sharp fall followed by a rebound can produce a smaller
five-day loss than five modest declines. Adjacent five-session windows share four daily
moves; many bad windows can therefore be evidence of one episode rather than many independent
stress events. The date reported is the end of the window.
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
    r5 = p.pct_change(5, fill_method=None).iloc[5:]
    r1 = p.pct_change(fill_method=None).iloc[1:]
    return q.by_asset(
        {
            "Worst day %": 100 * r1.min(),
            "Worst five %": 100 * r5.min(),
            "Five-day end": r5.idxmin(),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
