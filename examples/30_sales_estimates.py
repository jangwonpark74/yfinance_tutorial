"""Measure disagreement on sales

How wide is the analyst sales range relative to the consensus?

Select low, average and high revenue estimates with analyst counts.
Use a positive, finite average inside the reported range. Show a dispersion reading only with at least two contributors.
Compare the range as a percent of consensus alongside the number of contributing analysts.

Find the two synthetic rows where low equals high. Why does the row with one contributor show a blank while the row with four shows zero?

High minus low is not a confidence interval. The contributor set can differ across horizons.

Theory
------
How far apart are analysts' sales estimates for the same period? With a $100 billion average, a low
of $90 billion and a high of $110 billion span $20 billion, or 20% of the average. A $98–102 billion
range spans only 4%. Dividing by a positive average lets you compare widths across companies of
different sizes. One outlying analyst can widen the range; it doesn't tell you how many others
agree, or the probability that actual sales will land inside it.

A singleton can have identical low and high, but it says nothing about
disagreement among analysts. Equal endpoints with two or more reported
contributors can give an observed zero range (possibly after vendor rounding).
Keep raw fields and a reason when the count is missing, the endpoints are
inverted, or the average lies outside the endpoints. The two-contributor
floor is a reporting convention, not a claim of statistical precision.
"""

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("get_revenue_estimate", "Consensus sales range", 2)


def fetch():
    data = yf.Ticker("MSFT").get_revenue_estimate()
    selected = lab.check(data).reindex(
        columns=["low", "avg", "high", "numberOfAnalysts"]
    )
    return lab.check(selected).rename_axis("Horizon").reset_index()


def explore(frame):
    low, avg, high = (
        pd.to_numeric(frame[name], errors="coerce") for name in ("low", "avg", "high")
    )
    count = lab.whole_counts(frame["numberOfAnalysts"])
    finite = np.isfinite(low) & np.isfinite(avg) & np.isfinite(high)
    valid_bounds = finite & low.ge(0) & avg.gt(0) & low.le(avg) & avg.le(high)
    enough = count.ge(2)
    valid = valid_bounds & enough
    width = 100 * ((high.where(valid) - low.where(valid)) / avg.where(valid))
    status = pd.Series("Measured", index=frame.index)
    status.loc[~np.isfinite(width)] = "Unrepresentable range"
    status.loc[~enough] = "Fewer than two contributors"
    status.loc[count.isna()] = "Missing or invalid contributor count"
    status.loc[~valid_bounds] = "Missing or inconsistent estimates"
    return frame.assign(
        **{"Range / avg %": width.where(np.isfinite(width)), "Range status": status}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
