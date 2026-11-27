"""Distinguish basic and diluted share counts

How many additional weighted-average shares enter diluted EPS?

Read BasicAverageShares and DilutedAverageShares for each reporting year.
Subtract basic from diluted weighted-average shares and convert to millions.
Scale the difference by basic shares to compare fiscal years of different sizes.

Compare the size of the dilution percentage to the change in basic shares over time. Why are they not the same measure?

Weighted-average shares are not period-end shares outstanding. Potentially anti-dilutive instruments may be excluded.
"""

import yfinance as yf
import lab

CAPABILITY = ("get_income_stmt", "Dilutive share increment", 2)


def fetch():
    table = yf.Ticker("MSFT").get_income_stmt(freq="yearly")
    values = (
        lab.check(table)
        .reindex(["BasicAverageShares", "DilutedAverageShares"])
        .T.sort_index()
    )
    return lab.dated(lab.check(values)).rename(columns={"Date": "Fiscal end"})


def explore(frame):
    basic = frame["BasicAverageShares"]
    extra = frame["DilutedAverageShares"] - basic
    return frame[["Fiscal end"]].assign(
        **{
            "Basic shares mn": basic / 1e6,
            "Extra shares mn": extra / 1e6,
            "Increment %": 100 * extra / basic.where(basic > 0),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
