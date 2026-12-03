"""Join earnings to cash flow

How much operating cash did Microsoft report for each dollar of net income?

Fetch annual net income and operating cash flow separately.
Join the two series by fiscal end using an outer join, rather than assuming identical column positions.
Report the cash-minus-earnings dollar gap alongside the ratio; keep unmatched fiscal ends and explain unavailable ratios.

Hold operating cash fixed while replacing net earnings with a small profit, then a small loss. Compare the dollar gap with the volatile or unavailable ratio.

A large ratio can reflect temporary working-capital movements. It is not proof of earnings quality.

Theory
------
A customer buys on credit in December and pays in January. The sale can add to this year's earnings,
but its cash arrives next year. The cash-conversion ratio asks how many dollars of operating cash
arrived per dollar of positive net income in the period. It does not measure how profitable the sale
was.

The ratio can swing wildly near zero profit. With $1 billion of operating cash and $10 million of
earnings, it is 100, while cash minus earnings is $990 million. Change earnings to a $10 million
loss: this lab leaves the ratio blank, but the dollar gap is still meaningful at $1.01 billion. The
totals alone don't identify the cause of the gap.
"""

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = ("income_stmt + cash_flow", "Fiscal cash conversion", 2)


def fetch():
    stock = yf.Ticker("MSFT")
    net = lab.check(stock.get_income_stmt(freq="yearly")).reindex(["NetIncome"]).iloc[0]
    cash = (
        lab.check(stock.get_cash_flow(freq="yearly"))
        .reindex(["OperatingCashFlow"])
        .iloc[0]
    )
    return lab.dated(pd.concat([net, cash], axis=1).sort_index()).rename(
        columns={"Date": "Fiscal end"}
    )


def explore(frame):
    data = lab.daily_panel(frame.rename(columns={"Fiscal end": "Date"}))
    earnings = data["NetIncome"].where(np.isfinite(data["NetIncome"]))
    cash = data["OperatingCashFlow"].where(np.isfinite(data["OperatingCashFlow"]))
    status = pd.Series("Comparable", index=data.index)
    status = status.mask(earnings.le(0), "Nonpositive earnings")
    status = status.mask(earnings.isna(), "Earnings unavailable")
    status = status.mask(cash.isna(), "Operating cash unavailable")
    status = status.mask(cash.isna() & earnings.isna(), "Both statements unavailable")
    return (
        data.index.to_frame(name="Fiscal end")
        .assign(
            **{
                "Net income USD bn": earnings / 1e9,
                "Operating cash USD bn": cash / 1e9,
                "Cash / earnings": cash / earnings.where(earnings > 0),
                "Cash minus earnings USD bn": (cash - earnings) / 1e9,
                "Ratio status": status,
            }
        )
        .reset_index(drop=True)
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
