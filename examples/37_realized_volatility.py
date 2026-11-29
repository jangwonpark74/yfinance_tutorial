r"""Estimate rolling realized volatility

How different are the recent 10- and 20-observation volatility estimates for SPY?

Fetch a few months of adjusted closes and compute consecutive simple returns without filling missing prices.
Take the sample standard deviation over full 10- and 20-return windows.
Multiply daily volatility by the square root of 252 and by 100 to show an annualized percentage.

Run --gap-case. Compare keeping a scheduled missing close with deleting that row before differencing. When do the complete rolling windows resume?

Annualization assumes a trading-day convention and stable return variance; it is not a forecast or option-implied volatility.

Theory
------
Standard deviation first subtracts the average daily return, so it measures variation around
that average, not the size of a loss. A series of identical negative returns has zero sample
volatility despite losing wealth every day. The 10- and 20-day estimates use complete rolling
sets of returns, not just that many prices. Multiplying daily volatility by \(\sqrt{252}\) translates
units under a stable-variance, uncorrelated-return assumption; it does not reveal the next
year’s risk.

An explicit missing close breaks both adjacent one-session returns. In the fictional
schedule, a missing close separates an observed $100 from the next observed $110.
These marks show a 10% span, but not a 10% one-session return.
Dropping the missing row first would manufacture a dated one-session shock and an
annualized estimate of about 50.2%. Keep the missing row and the estimate stays blank
until ten complete one-session returns follow. The 20-return estimate recovers later.
A row absent altogether still requires an independent schedule to detect.
"""

import sys

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("history + rolling.std", "Annualized historical volatility", 2)


def fetch():
    bars = yf.Ticker("SPY").history(period="3mo", auto_adjust=False)
    return lab.dated(lab.check(bars)[["Adj Close"]])


def volatility_table(frame):
    frame = lab.daily_panel(frame).reset_index()
    changes = lab.usable_prices(frame["Adj Close"]).pct_change(fill_method=None)
    for n in (10, 20):
        frame[f"{n}-day vol %"] = (
            changes.rolling(n, min_periods=n).std(ddof=1) * 252**0.5 * 100
        )
    return frame


def explore(frame):
    return volatility_table(frame).tail(6)


def gap_case():
    """Contrast an explicit missing session with an intentionally compressed price grid."""
    dates = pd.bdate_range("2025-01-06", periods=32).strftime("%Y-%m-%d")
    tape = pd.DataFrame({"Date": dates, "Adj Close": [100.0] * 10 + [None] + [110.0] * 21})
    kept = volatility_table(tape).set_index("Date")
    wrong = volatility_table(tape.dropna()).set_index("Date")
    rows = kept.loc[dates[[11, 20, 21, 30, 31]], ["10-day vol %", "20-day vol %"]].copy()
    rows["Compressed 10-day vol % (wrong)"] = wrong["10-day vol %"]
    return rows.reset_index()


if __name__ == "__main__":
    if sys.argv[1:] == ["--gap-case"]:
        print(gap_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    else:
        lab.run(__file__, fetch, explore)
