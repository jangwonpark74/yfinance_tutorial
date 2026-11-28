"""Estimate rolling realized volatility

How different are the recent 10- and 20-observation volatility estimates for SPY?

Fetch a few months of adjusted closes and compute consecutive simple returns without filling missing prices.
Take the sample standard deviation over full 10- and 20-return windows.
Multiply daily volatility by the square root of 252 and by 100 to show an annualized percentage.

Change the short window to five. Which estimate responds more quickly to a single large return?

Annualization assumes a trading-day convention and stable return variance; it is not a forecast or option-implied volatility.

Theory
------
Standard deviation first subtracts the average daily return, so it measures variation around
that average, not the size of a loss. A series of identical negative returns has zero sample
volatility despite losing wealth every day. The 10- and 20-day estimates use complete rolling
sets of returns, not just that many prices. Multiplying daily volatility by √252 translates
units under a stable-variance, uncorrelated-return assumption; it does not reveal the next
year’s risk.
"""

import yfinance as yf
import lab

CAPABILITY = ("history + rolling.std", "Annualized historical volatility", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="3mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Adj Close"]])


def explore(frame):
    frame = lab.daily_panel(frame).reset_index()
    changes = lab.usable_prices(frame["Adj Close"]).pct_change(fill_method=None)
    for n in (10, 20):
        frame[f"{n}-day vol %"] = (
            changes.rolling(n, min_periods=n).std(ddof=1) * 252**0.5 * 100
        )
    return frame.tail(6)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
