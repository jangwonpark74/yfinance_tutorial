r"""Estimate rolling realized volatility

How different are the recent 10- and 20-observation volatility estimates for SPY?

Fetch a few months of adjusted closes and compute consecutive simple returns without filling missing prices.
Take the sample standard deviation over full 10- and 20-return windows.
Multiply daily volatility by the square root of 252 and by 100 to show an annualized percentage.

Run --gap-case. Compare keeping a scheduled missing close with deleting that row before differencing. When do the complete rolling windows resume?

Annualization assumes a trading-day convention and stable return variance; it is not a forecast or option-implied volatility.

Theory
------
Could an investment lose money every day and still have zero measured volatility? Yes, if its daily
percentage loss is identical every time. Standard deviation measures how much returns differ from
their own average, not how much wealth you lost. Each rolling estimate needs 10 or 20 complete daily
returns, not merely that many closing prices.

Multiplying daily standard deviation by \(\sqrt{252}\) expresses it on a yearly scale. That
conversion assumes stable daily variance and no correlation between daily returns. It doesn't tell
you what next year's losses will be.

An explicit missing close breaks both adjacent one-session returns. In the fictional
schedule, a missing close separates an observed $100 from the next observed $110.
These marks show a 10% span, but not a 10% one-session return.
Dropping the missing row first would manufacture a dated one-session shock and an
annualized estimate of about 50.2%. Keep the missing row and the estimate stays blank
until ten complete one-session returns follow. The 20-return estimate recovers later.
A row absent altogether still requires an independent schedule to detect.

A fully observed series can still measure the wrong kind of movement.
In the optional synthetic closing-mark case, the bid and ask are fixed at
$99 and $101 across 11 sessions. Last trades alternate sides, so the last
price rises by about 2.02% on one interval and falls by about 1.98% on the
next:
\[
r_{\mathrm{last,up}}=\frac{101}{99}-1,\qquad
r_{\mathrm{last,down}}=\frac{99}{101}-1.
\]
The ten-return window has about 33.47% annualized last-price volatility
under the lab's convention, but the $100 midpoint never changes. This
illustrates bid–ask bounce with synchronized, known quotes; it does not
mean a midpoint is executable, or that real last-price dispersion can
always be removed without an independent quote record. The archived daily
adjusted closes do not identify the side of the last trade.

Run `uv run --offline --no-sync python examples/46_realized_volatility.py --mark-case`
to compare both price bases on the same dates.

"""

import sys

import lab
import pandas as pd
import yfinance as yf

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
    tape = pd.DataFrame(
        {"Date": dates, "Adj Close": [100.0] * 10 + [None] + [110.0] * 21}
    )
    kept = volatility_table(tape).set_index("Date")
    wrong = volatility_table(tape.dropna()).set_index("Date")
    rows = kept.loc[
        dates[[11, 20, 21, 30, 31]], ["10-day vol %", "20-day vol %"]
    ].copy()
    rows["Compressed 10-day vol % (wrong)"] = wrong["10-day vol %"]
    return rows.reset_index()


def mark_case():
    """Use the same volatility pipeline on synthetic last-sale and quote-midpoint series."""
    dates = pd.bdate_range("2025-02-03", periods=11).strftime("%Y-%m-%d")
    tape = pd.DataFrame(
        {
            "Date": dates,
            "Bid": 99,
            "Ask": 101,
            "Last trade": [99, 101] * 5 + [99],
        }
    )
    tape["Midpoint"] = (tape["Bid"] + tape["Ask"]) / 2
    for field in ("Last trade", "Midpoint"):
        marked = tape[["Date", field]].rename(columns={field: "Adj Close"})
        tape[f"{field} 10-day vol %"] = volatility_table(marked)["10-day vol %"]
    return tape


if __name__ == "__main__":
    if sys.argv[1:] == ["--gap-case"]:
        print(gap_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    elif sys.argv[1:] == ["--mark-case"]:
        print(
            "Original synthetic data: fixed quote and closing trades alternating bid and ask."
        )
        print(
            mark_case().to_string(
                index=False, na_rep="Withheld", float_format="{:.4f}".format
            )
        )
    else:
        lab.run(__file__, fetch, explore)
