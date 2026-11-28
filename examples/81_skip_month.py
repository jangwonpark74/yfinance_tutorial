"""Rank trailing momentum without the latest month

How does skipping recent returns change a trailing momentum ranking?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare a trailing 252-session return with the subwindow ending 21 sessions ago, using the same starting price.

Compare ranks before and after skipping the recent month. Which recent moves explain the changes?

A four-ETF cross-section is for demonstration. Lookbacks are trading-session approximations, not calendar months.

Theory
------
Both scores start at the same price 252 observed intervals ago. The skip score ends 21
intervals before today. The full growth factor equals the skip-period factor times the
last-month factor; you cannot remove the month by simply subtracting two simple returns. A
hypothetical path of 100 → 120 → 108 gives +20% before the skipped month and +8% over the
full window, with no change in the earlier history. The “month” here is a count of sessions,
not a calendar month-end.

The two ranks use the same assets and average tied positions. A positive rank
improvement means skipping the latest 21 intervals moves an asset closer to rank one.
Look at the separately compounded return on those excluded intervals to explain
the shift. The three dates identify observed closes; this is not a simulation of
a strategy or evidence that the improved rank predicts higher returns.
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
    recent = p.iloc[-1] / p.iloc[-22] - 1
    full_rank = full.rank(ascending=False, method="average")
    skip_rank = skip.rank(ascending=False, method="average")
    out = q.by_asset(
        {
            "Full year %": 100 * full,
            "Skip month %": 100 * skip,
            "Skip rank": skip_rank,
            "Full rank": full_rank,
            "Rank improvement from skip": full_rank - skip_rank,
            "Latest 21 intervals %": 100 * recent,
            "Start close": p.index[-253],
            "Skip through": p.index[-22],
            "As of": p.index[-1],
        }
    )
    return out.sort_values(["Skip rank", "Asset"])


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
