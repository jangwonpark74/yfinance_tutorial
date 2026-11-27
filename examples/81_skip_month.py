"""Rank trailing momentum without the latest month

How does skipping recent returns change a trailing momentum ranking?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare a trailing 252-session return with the subwindow ending 21 sessions ago, using the same starting price.

Compare ranks before and after skipping the recent month. Which recent moves explain the changes?

A four-ETF cross-section is for demonstration. Lookbacks are trading-session approximations, not calendar months.
"""

import lab
import quant_input as q

CAPABILITY = (
    "yf.download + skip month",
    "Rank trailing momentum without the latest month",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    p = q.prices(frame)
    if len(p) < 253:
        raise ValueError("need at least 253 closes")
    base = p.iloc[-253]
    full = p.iloc[-1] / base - 1
    skip = p.iloc[-22] / base - 1
    out = q.by_asset(
        {
            "Full year %": 100 * full,
            "Skip month %": 100 * skip,
            "Skip rank": skip.rank(ascending=False),
            "As of": p.index[-1],
        }
    )
    return out.sort_values("Skip rank")


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
