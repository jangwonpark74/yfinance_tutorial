"""Trace a dollar of sales through the income statement

How much of a sales dollar remains after production costs and operating expenses?

Read revenue, gross profit and operating income for the same fiscal year.
Divide each profit measure by positive revenue to express it per dollar of sales.
Subtract operating margin from gross margin in percentage points, not percent change.

Find the period with the widest gap. Which expense lines would you inspect next?

A margin bridge is descriptive. Different business mixes and accounting policies complicate comparisons.

Theory
------
Both margins use the same sales dollar. If $100 of sales yields $40 gross profit but $25
operating income, 15 cents of each sales dollar separates the two levels of profit. That is a
15 percentage-point gap, not a 15% fall in earnings. The gap isolates the net charges between
the two reported profit lines; interest and income taxes are not what this bridge measures.
"""

import yfinance as yf
import lab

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
    sales = frame["TotalRevenue"].where(frame["TotalRevenue"] > 0)
    result = frame[["Fiscal end"]].copy()
    result["Gross margin %"] = 100 * frame["GrossProfit"] / sales
    result["Operating margin %"] = 100 * frame["OperatingIncome"] / sales
    result["Gap pp"] = result["Gross margin %"] - result["Operating margin %"]
    return result


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
