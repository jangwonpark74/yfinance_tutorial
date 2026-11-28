"""Distinguish basic and diluted share counts

How many additional weighted-average shares enter diluted EPS?

Read BasicAverageShares and DilutedAverageShares for each reporting year.
Subtract basic from diluted weighted-average shares and convert to millions.
Compare the share-count increment with the EPS reduction that the denominator alone would imply at fixed positive earnings.

Set basic shares to 100 million and diluted shares to 125 million. Reconcile the 25% share increment to the 20% reduction in EPS with fixed earnings.

Weighted-average shares are not period-end shares outstanding. Potentially anti-dilutive instruments may be excluded.

Theory
------
Keep profit fixed to isolate the effect of the share count. With $100 million of earnings and
100 million basic shares, EPS is $1. If the comparable diluted denominator is 125 million,
EPS would be $0.80 on the same numerator. A 25% increase in shares does not imply a 25% fall
in EPS because the shares enter a denominator. The lab compares weighted-average counts, not
the number of shares issued on the reporting date.
In the constant-earnings sensitivity, the EPS reduction fraction is one minus
basic divided by diluted, or the extra shares divided by diluted shares. The
reported EPS calculation can use a different earnings numerator. These columns
isolate denominator sensitivity; they do not reconstruct actual diluted EPS.
"""

import pandas as pd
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
    data = lab.daily_panel(frame.rename(columns={"Fiscal end": "Date"}))
    basic = lab.usable_prices(data["BasicAverageShares"])
    diluted = lab.usable_prices(data["DilutedAverageShares"])
    available = basic.notna() & diluted.notna()
    inverted = available & diluted.lt(basic)
    extra = (diluted - basic).where(available & ~inverted)
    status = pd.Series("Comparable counts", index=data.index)
    status = status.mask(~available, "Unavailable: missing or invalid count")
    status = status.mask(inverted, "Review diluted below basic")
    return data.index.to_frame(name="Fiscal end").assign(
        **{
            "Basic shares mn": basic / 1e6,
            "Diluted shares mn": diluted / 1e6,
            "Extra shares mn": extra / 1e6,
            "Increment %": 100 * extra / basic,
            "Fixed-earnings EPS reduction %": 100 * extra / diluted,
            "Count status": status,
        }
    ).reset_index(drop=True)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
