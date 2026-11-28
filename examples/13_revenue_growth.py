"""Measure fiscal-year revenue growth

How fast did Microsoft’s reported annual sales grow?

Request the annual income statement and select TotalRevenue by label.
Transpose the period-end columns and sort oldest first. Look up the same fiscal end a year earlier.
Show the exact prior fiscal end and sales base. Report the annual dollar change separately from growth over a positive prior base.

Remove a middle year, or compare February 29 with the preceding February 28. Confirm that neither silently supplies a prior-year base.

Fiscal year-end is not the filing date. These historical figures may incorporate restatements.

Theory
------
Growth measures the change relative to the earlier sales base: (current sales − prior sales)
/ prior sales. A move from $100 billion to $110 billion is 10% growth; subtracting the two
numbers alone gives dollars, not a rate. Requiring the same fiscal end one year earlier
prevents a missing year from turning a two-year change into an annual one. A changed fiscal
year-end can leave a genuine company with no exact match under this convention.
February 29 has no exact February 29 match in the previous year, so it is not
silently matched to February 28. A confirmed zero prior revenue can support
a dollar change but cannot be the denominator of a growth percentage.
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
    data = lab.daily_panel(frame.rename(columns={"Fiscal end": "Date"}))
    sales = data["TotalRevenue"]
    sales = sales.where(sales.ge(0) & sales.lt(float("inf")))
    # Match the date label literally; a calendar offset would clamp February 29.
    prior_labels = pd.Index([f"{int(day[:4]) - 1:04d}{day[4:]}" for day in sales.index])
    previous = sales.reindex(prior_labels).set_axis(sales.index)
    matched = pd.Series(prior_labels, index=sales.index).where(prior_labels.isin(sales.index))
    return sales.index.to_frame(name="Fiscal end").assign(
        **{
            "Sales USD bn": sales / 1e9,
            "Prior fiscal end": matched,
            "Prior sales USD bn": previous / 1e9,
            "YoY sales change USD bn": (sales - previous) / 1e9,
            "YoY %": 100 * (sales / previous.where(previous > 0) - 1),
        }
    ).reset_index(drop=True)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
