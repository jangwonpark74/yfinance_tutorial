"""See what a dividend changes

Why can two close-to-close returns for the same ETF disagree?

Request SPY for March 18–26, 2025 with corporate actions and both close columns. The end date is exclusive.
Compute the one-session percentage change independently for Close and Adj Close. The first row has no preceding observation.
Find the nonzero Dividends row and compare the two return columns there; the adjustment accounts for distributions.

Inspect the ex-dividend row. Would adding that cash dividend again to the adjusted series count it twice?

Close with auto_adjust=False is Yahoo’s ordinary close, not proof of as-traded, point-in-time prices. Adj Close history can be revised.

Theory
------
On an ex-dividend date, compare two balance sheets, not just two price tags. If a share
closes at $100 before a $2 distribution and at $98 afterward, the price return is −2%, but
the eligible holder has $98 of stock plus $2 receivable: no loss before tax. Over this single
interval the holder’s gross return factor is (ending price + dividend) / starting price.
Adjusted-close ratios aim to carry distributions through a longer series; an adjusted level
is not the price paid for a share.
"""

import yfinance as yf
import lab


def fetch():
    bars = yf.Ticker("SPY").history(
        start="2025-03-18", end="2025-03-26", auto_adjust=False, actions=True
    )
    return lab.dated(bars[["Close", "Adj Close", "Dividends", "Stock Splits"]])


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    for price in ["Close", "Adj Close"]:
        frame[f"{price} change %"] = lab.usable_prices(frame[price]).pct_change(fill_method=None) * 100
    return frame


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
