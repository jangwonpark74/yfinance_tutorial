"""Compare working capital with the current ratio

Can a company show growing working capital while its current ratio falls?

Select current assets and current liabilities on the balance sheet.
Subtract the two balances and scale dollars to billions.
Divide current assets by positive current liabilities. Compare this unitless multiple to the dollar measure.

Hold working capital constant but increase both sides by the same amount. What happens to the ratio?

This is a balance-sheet snapshot, not a cash-flow forecast or a guarantee that assets can be sold quickly.

Theory
------
Working capital measures a dollar cushion; the current ratio measures coverage per dollar
due. Suppose a firm with $120 of current assets and $100 of current liabilities borrows
another $30 short term and keeps the cash. Its $20 cushion is unchanged, but its ratio falls
from 1.20 to about 1.15. Neither number tells you whether receivables will arrive before the
bills fall due.
"""

import yfinance as yf
import lab

CAPABILITY = ("get_balance_sheet", "Working capital & current ratio", 2)


def fetch():
    table = yf.Ticker("MSFT").get_balance_sheet(freq="yearly")
    values = (
        lab.check(table).reindex(["CurrentAssets", "CurrentLiabilities"]).T.sort_index()
    )
    return lab.dated(lab.check(values)).rename(columns={"Date": "Fiscal end"})


def explore(frame):
    assets, debts = frame["CurrentAssets"], frame["CurrentLiabilities"]
    return frame[["Fiscal end"]].assign(
        **{
            "Working capital USD bn": (assets - debts) / 1e9,
            "Current ratio": assets / debts.where(debts > 0),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
