"""Measure concentration in disclosed holdings

How much of QQQ is accounted for by its first three disclosed positions?

Retrieve top_holdings and keep Yahoo’s symbol index and fractional weights.
Sort disclosed holdings by weight. Do not rescale them to sum to one.
Accumulate their weights: the third row shows the fund share accounted for by the three largest disclosed positions.

Compare the first and fifth cumulative values. Would normalizing the top list to 100% answer the same question?

Only a published subset is visible. Do not treat this list as the fund’s complete portfolio.

Theory
------
The cumulative column estimates the exposure carried by the largest disclosed holdings, using
the whole fund as denominator. Two names at 8% and 5% account for 13 cents per fund dollar.
Calling the first name 8/13 of the fund instead would mistake the selected list for the
portfolio. If a holding weight is unknown, the cumulative total from that row on is also
unknown, even when a later individual weight is available.
"""

import yfinance as yf
import lab

CAPABILITY = ("funds_data.top_holdings", "Cumulative disclosed weight", 2)


def fetch():
    top = lab.check(yf.Ticker("QQQ").funds_data.top_holdings)
    return top[["Name", "Holding Percent"]].rename_axis("Ticker").reset_index()


def explore(frame):
    rows = frame.sort_values("Holding Percent", ascending=False).copy()
    rows["Fund weight %"] = 100 * rows.pop("Holding Percent")
    rows["Cumulative %"] = rows["Fund weight %"].cumsum(skipna=False)
    return rows


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
