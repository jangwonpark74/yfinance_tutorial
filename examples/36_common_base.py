"""Rebase two assets to the same starting value

How did SPY and IWM evolve from the first date both had a valid adjusted close?

Download adjusted closes and find the first date where both funds have positive prices.
Set each value on that common date to 100. Preserve all later dates, including missing observations.
Read an index level of 105 as a 5% change from that anchor, regardless of the original share prices.

Remove the first IWM price and check whether both series now start on the same later date.

A rebased price path is not a portfolio simulation. The chosen base date materially affects the comparison.

Theory
------
Treat the base value of 100 as an equal starting investment, not a common share count. If one
adjusted price goes from $50 to $60, its index goes to 120; a $100 share that goes to $110
reaches only 110. Choosing the first date with positive prices for both prevents one line
from quietly accumulating returns before the other starts. Rebasing changes the level on the
chart, never the underlying percentage change between two valid dates.
"""

import yfinance as yf
import lab

CAPABILITY = ("yf.download + rebasing", "Common-base index paths", 3)


def fetch():
    symbols = ["SPY", "IWM"]
    raw = yf.download(
        symbols,
        period="1mo",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Adj Close"].reindex(columns=symbols))


def explore(frame):
    prices = lab.usable_prices(lab.daily_panel(frame))
    valid = prices.notna().all(axis=1)
    if not valid.any():
        raise ValueError("no common positive anchor")
    base = valid[valid].index[0]
    return (
        (prices.loc[base:] / prices.loc[base] * 100).add_suffix(" index").reset_index()
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
