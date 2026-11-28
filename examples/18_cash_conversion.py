"""Join earnings to cash flow

How much operating cash did Microsoft report for each dollar of net income?

Fetch annual net income and operating cash flow separately.
Join the two series by fiscal end using an outer join, rather than assuming identical column positions.
Report the cash-minus-earnings dollar gap alongside the ratio; keep unmatched fiscal ends and explain unavailable ratios.

Hold operating cash fixed while replacing net earnings with a small profit, then a small loss. Compare the dollar gap with the volatile or unavailable ratio.

A large ratio can reflect temporary working-capital movements. It is not proof of earnings quality.

Theory
------
A sale on credit can raise net income this year without bringing in cash until next year.
Later collection can raise cash flow without creating new earnings. Operating cash divided by
positive net income therefore measures conversion for a period, not the profitability of each
sale. When earnings approach zero the ratio can explode even with modest cash flow; when
earnings are nonpositive this lab leaves the ratio blank rather than reversing its
interpretation. The cash-minus-earnings amount remains defined on a loss
year if both statements are present. It is a difference of two reported totals,
not a breakdown of working capital, noncash items or accounting quality. For
example, $1 billion of cash and $10 million of earnings give a ratio of 100
and a gap of $990 million. A $10 million loss makes the ratio unavailable
but leaves a $1.01 billion gap.
"""

import numpy as np
import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("income_stmt + cash_flow", "Fiscal cash conversion", 2)


def fetch():
    stock = yf.Ticker("MSFT")
    net = lab.check(stock.get_income_stmt(freq="yearly")).reindex(["NetIncome"]).iloc[0]
    cash = lab.check(stock.get_cash_flow(freq="yearly")).reindex(["OperatingCashFlow"]).iloc[0]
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
    return data.index.to_frame(name="Fiscal end").assign(
        **{
            "Net income USD bn": earnings / 1e9,
            "Operating cash USD bn": cash / 1e9,
            "Cash / earnings": cash / earnings.where(earnings > 0),
            "Cash minus earnings USD bn": (cash - earnings) / 1e9,
            "Ratio status": status,
        }
    ).reset_index(drop=True)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
