r"""Trace a dollar of sales through the income statement

How much of a sales dollar remains after production costs and operating expenses?

Read revenue, gross profit and operating income for the same fiscal year.
Divide each profit measure by positive revenue to express it per dollar of sales.
Subtract operating margin from gross margin in percentage points. For matched fiscal years, calculate the reported operating-income change. Decompose it only if both years have valid operating margins.

In the synthetic exercise, explain how $20 billion in extra sales still leaves operating income $1 billion lower. Then remove prior-year revenue and check which outputs are still observable.

A margin bridge is descriptive. Different business mixes and accounting policies complicate comparisons.

Theory
------
Follow one sales dollar down the income statement. If $100 of sales leaves $40 after the cost of
goods sold and $25 in operating income, the gross margin is 40% and the operating margin is 25%. The
business used another 15 cents per sales dollar between those two lines. That difference is 15
percentage points; it is not a 15% fall in profit. Interest and income tax come later, so they do
not explain this gap.

To explain the dollar change between two fiscal years, first change sales
while holding the previous operating margin constant. Then apply the margin
change to the new sales base. For sales \(S\), operating margin \(m\), and
operating income \(O\), subscripts 0 and 1 denote the prior and current year:
\[
O_1-O_0=(S_1-S_0)m_0+S_1(m_1-m_0).
\] At $100 billion in sales and 25% margin, a move
to $120 billion and 20% margin adds $5 billion from higher sales and loses
$6 billion from lower margin, for a $1 billion decline. This is a sales-first
accounting bridge, not an estimate of unit volume or a causal claim. Reversing
the order would assign $4 billion to higher sales and negative $5 billion to
lower margin, with the same total change. Pair only
the same fiscal month and day one year earlier; a missing year or date change
does not create a two-year “annual” bridge. When revenue is missing or
nonpositive, report the difference of the two finite operating-income lines if
available, but leave the sales and margin effects blank. A missing bridge does
not make a reported profit change zero or unknown.
"""

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("get_income_stmt", "Gross and operating margin bridge", 2)


def fetch():
    table = yf.Ticker("MSFT").get_income_stmt(freq="yearly")
    values = (
        lab.check(table)
        .reindex(["TotalRevenue", "GrossProfit", "OperatingIncome"])
        .T.sort_index()
    )
    return lab.dated(lab.check(values)).rename(columns={"Date": "Fiscal end"})


def explore(frame):
    data = lab.daily_panel(frame.rename(columns={"Fiscal end": "Date"}))
    dates = pd.DatetimeIndex(data.index)
    data.index = dates
    sales = lab.usable_prices(data["TotalRevenue"])
    gross = data["GrossProfit"].where(np.isfinite(data["GrossProfit"]))
    operating = data["OperatingIncome"].where(np.isfinite(data["OperatingIncome"]))
    margin = operating / sales
    prior = dates - pd.DateOffset(years=1)
    # Do not treat February 28 as the same fiscal end as February 29.
    same_day = (dates.month == prior.month) & (dates.day == prior.day)
    prior_sales = pd.Series(sales.reindex(prior).to_numpy(), index=dates).where(
        same_day
    )
    prior_margin = pd.Series(margin.reindex(prior).to_numpy(), index=dates).where(
        same_day
    )
    prior_operating = pd.Series(operating.reindex(prior).to_numpy(), index=dates).where(
        same_day
    )
    bridge_available = np.isfinite(margin) & np.isfinite(prior_margin)
    return pd.DataFrame(
        {
            "Fiscal end": dates.strftime("%Y-%m-%d"),
            "Gross margin %": 100 * gross / sales,
            "Operating margin %": 100 * margin,
            "Gap pp": 100 * (gross / sales - margin),
            "Operating income USD bn": operating / 1e9,
            "Op income change USD bn": (operating - prior_operating) / 1e9,
            "Sales effect USD bn": ((sales - prior_sales) * prior_margin / 1e9).where(
                bridge_available
            ),
            "Margin effect USD bn": (sales * (margin - prior_margin) / 1e9).where(
                bridge_available
            ),
        }
    ).reset_index(drop=True)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
