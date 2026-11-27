"""Read a fund’s asset mix

How much of SPY is reported as equities, cash or other assets?

Retrieve the fund’s asset_classes mapping rather than inferring allocation from its name.
Turn fractional weights into percentages without renormalizing the disclosed values.
Sort largest first and inspect small or zero positions alongside the dominant allocation.

Try a bond ETF. Which categories change and does the reported total equal exactly 100%?

A reported zero and a missing category are different. Rounding and update timing can affect the total.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("funds_data.asset_classes", "Reported asset allocation", 2)


def fetch():
    weights = yf.Ticker("SPY").funds_data.asset_classes
    return (
        pd.Series(weights, dtype=float)
        .rename_axis("Asset class")
        .reset_index(name="Weight")
    )


def explore(frame):
    return (
        frame.assign(**{"Weight %": 100 * frame["Weight"]})
        .drop(columns="Weight")
        .sort_values("Weight %", ascending=False)
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
