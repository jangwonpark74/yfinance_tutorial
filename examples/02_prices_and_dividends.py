"""See what a dividend changes

Why can two close-to-close returns for the same ETF disagree?

Request SPY for March 18–26, 2025 with corporate actions and both close columns. The end date is exclusive.
Compute the one-session percentage change independently for Close and Adj Close. The first row has no preceding observation.
Find the nonzero Dividends row and compare the two return columns there; the adjustment accounts for distributions.

Inspect the ex-dividend row. Would adding that cash dividend again to the adjusted series count it twice?

Close with auto_adjust=False is Yahoo’s ordinary close, not proof of as-traded, point-in-time prices. Adj Close history can be revised.
"""

import yfinance as yf
import lab


def fetch():
    bars = yf.Ticker("SPY").history(
        start="2025-03-18", end="2025-03-26", auto_adjust=False, actions=True
    )
    return lab.dated(bars[["Close", "Adj Close", "Dividends", "Stock Splits"]])


def explore(frame):
    for price in ["Close", "Adj Close"]:
        frame[f"{price} change %"] = frame[price].pct_change(fill_method=None) * 100
    return frame


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
