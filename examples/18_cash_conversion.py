"""Join earnings to cash flow

How much operating cash did Microsoft report for each dollar of net income?

Fetch annual net income and operating cash flow separately.
Join the two series by fiscal end using an outer join, rather than assuming identical column positions.
Compute operating cash flow divided by positive net income; retain unmatched years.

Remove one cash-flow observation and replay explore(). Which row survives, and what happens to its ratio?

A large ratio can reflect temporary working-capital movements. It is not proof of earnings quality.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("income_stmt + cash_flow", "Fiscal cash conversion", 2)


def fetch():
    stock = yf.Ticker("MSFT")
    net = lab.check(stock.get_income_stmt()).loc["NetIncome"]
    cash = lab.check(stock.get_cash_flow()).loc["OperatingCashFlow"]
    return lab.dated(pd.concat([net, cash], axis=1).sort_index()).rename(
        columns={"Date": "Fiscal end"}
    )


def explore(frame):
    earnings = frame["NetIncome"]
    return frame[["Fiscal end"]].assign(
        **{
            "Net income USD bn": earnings / 1e9,
            "Operating cash USD bn": frame["OperatingCashFlow"] / 1e9,
            "Cash / earnings": frame["OperatingCashFlow"]
            / earnings.where(earnings > 0),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
