"""Measure disagreement on sales

How wide is the analyst sales range relative to the consensus?

Select low, average and high revenue estimates with analyst counts.
Use the reported average as the common denominator for each horizon.
Compare the range as a percent of consensus alongside the number of contributing analysts.

Which horizon has the fewest analysts? Does a narrow range still convince you there?

High minus low is not a confidence interval. The contributor set can differ across horizons.

Theory
------
Dividing the high–low spread by the positive average measures disagreement relative to the
size of the revenue estimate. At an average of $100 billion, estimates spanning $90–110
billion give a width of 20%; $98–102 billion gives 4%. Those ranges say nothing about how the
analysts are distributed inside them. One distant estimate can move an endpoint, particularly
when few analysts cover the horizon.
"""

import yfinance as yf
import lab

CAPABILITY = ("get_revenue_estimate", "Consensus sales range", 2)


def fetch():
    data = yf.Ticker("MSFT").get_revenue_estimate()
    selected = lab.check(data).reindex(
        columns=["low", "avg", "high", "numberOfAnalysts"]
    )
    return lab.check(selected).rename_axis("Horizon").reset_index()


def explore(frame):
    width = frame["high"] - frame["low"]
    return frame.assign(
        **{"Range / avg %": 100 * width / frame["avg"].where(frame["avg"] > 0)}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
