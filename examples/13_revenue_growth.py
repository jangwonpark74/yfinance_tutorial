"""Measure fiscal-year revenue growth

How fast did Microsoft’s reported annual sales grow?

Request the annual income statement and select TotalRevenue by label.
Transpose the period-end columns and sort oldest first. Look up the same fiscal end a year earlier.
Divide sales by prior-year sales and subtract one. Show sales in USD billions beside the percentage.

Remove a middle year. Why should the following year lose its growth estimate?

Fiscal year-end is not the filing date. These historical figures may incorporate restatements.

Theory
------
Growth measures the change relative to the earlier sales base: (current sales − prior sales)
/ prior sales. A move from $100 billion to $110 billion is 10% growth; subtracting the two
numbers alone gives dollars, not a rate. Requiring the same fiscal end one year earlier
prevents a missing year from turning a two-year change into an annual one. A changed fiscal
year-end can leave a genuine company with no exact match under this convention.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("get_income_stmt", "Fiscal sales & YoY growth", 2)


def fetch():
    table = yf.Ticker("MSFT").get_income_stmt(freq="yearly")
    values = lab.check(table).reindex(["TotalRevenue"]).T.sort_index()
    return lab.dated(lab.check(values)).rename(columns={"Date": "Fiscal end"})


def explore(frame):
    f = frame.set_index(pd.to_datetime(frame["Fiscal end"]))
    sales = f["TotalRevenue"]
    prior = sales.reindex(f.index - pd.DateOffset(years=1)).to_numpy()
    previous = pd.Series(prior, index=f.index)
    f["Sales USD bn"] = sales / 1e9
    f["YoY %"] = 100 * (sales / previous.where(previous > 0) - 1)
    return f[["Fiscal end", "Sales USD bn", "YoY %"]].reset_index(drop=True)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
