r"""Measure fiscal-year revenue growth

How fast did Microsoft’s reported annual sales grow?

Request the annual income statement and select TotalRevenue by label.
Transpose the period-end columns and sort oldest first. Look up the same fiscal end a year earlier.
Show the exact prior fiscal end and sales base. Report the annual dollar change separately from growth over a positive prior base.

Remove a middle year, or compare February 29 with the preceding February 28. Confirm that neither silently supplies a prior-year base.

Fiscal year-end is not the filing date. These historical figures may incorporate restatements.

Theory
------
If annual sales rise from $100 billion to $110 billion, the business sold $10 billion more, or 10%
more than the year before. The earlier year is the base. In symbols, growth is
\(\frac{S_t-S_{t-1}}{S_{t-1}}\), where each S is a full year's sales. If the earlier year had zero
sales, you can still report the dollar increase but not a percentage.

The lab requires a fiscal year ending on the same month and day one year earlier. It won't call a
two-year increase one year's growth just because a row is missing. A changed fiscal year-end or a
February 29 without an exact prior-year match leaves the rate blank under this rule.
"""

import lab
import pandas as pd
import yfinance as yf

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
    matched = pd.Series(prior_labels, index=sales.index).where(
        prior_labels.isin(sales.index)
    )
    return (
        sales.index.to_frame(name="Fiscal end")
        .assign(
            **{
                "Sales USD bn": sales / 1e9,
                "Prior fiscal end": matched,
                "Prior sales USD bn": previous / 1e9,
                "YoY sales change USD bn": (sales - previous) / 1e9,
                "YoY %": 100 * (sales / previous.where(previous > 0) - 1),
            }
        )
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
