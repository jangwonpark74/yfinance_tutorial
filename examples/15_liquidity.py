"""Compare working capital with the current ratio

Can a company show growing working capital while its current ratio falls?

Select current assets and current liabilities on the balance sheet.
Subtract the two balances and scale dollars to billions.
Divide current assets by positive current liabilities. Reconcile the annual change in working capital to changes in both balance-sheet lines.

Make current assets rise by $40 and current liabilities by $35 from $120 and $100 respectively. Explain how the dollar cushion grows while the ratio falls.

This is a balance-sheet snapshot, not a cash-flow forecast or a guarantee that assets can be sold quickly.

Theory
------
Working capital measures a dollar cushion; the current ratio measures coverage per dollar
due. Suppose a firm with $120 of current assets and $100 of current liabilities borrows
another $30 short term and keeps the cash. Its $20 cushion is unchanged, but its ratio falls
from 1.20 to about 1.15. Neither number tells you whether receivables will arrive before the
bills fall due.
To explain the dollar change, add the change in current assets and subtract the
change in current liabilities. Match only the same fiscal month and day one
year earlier in this fixed-year-end example. If either balance is unavailable
or the fiscal date changes, do not turn the difference into an annual bridge.
This bridge reconciles two balance sheets; it is not a statement of cash flows.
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
    data = lab.daily_panel(frame.rename(columns={"Fiscal end": "Date"}))
    balances = data[["CurrentAssets", "CurrentLiabilities"]]
    balances = balances.where(balances.ge(0) & balances.lt(float("inf")))
    prior_dates = [f"{int(day[:4]) - 1:04d}{day[4:]}" for day in balances.index]
    prior = balances.reindex(prior_dates).set_axis(balances.index)
    comparable = balances.notna().all(axis=1) & prior.notna().all(axis=1)
    assets, debts = balances["CurrentAssets"], balances["CurrentLiabilities"]
    asset_effect = ((assets - prior["CurrentAssets"]) / 1e9).where(comparable)
    debt_effect = ((prior["CurrentLiabilities"] - debts) / 1e9).where(comparable)
    ratio = assets / debts.where(debts > 0)
    prior_ratio = prior["CurrentAssets"] / prior["CurrentLiabilities"].where(prior["CurrentLiabilities"] > 0)
    return data.index.to_frame(name="Fiscal end").assign(
        **{
            "Working capital USD bn": (assets - debts) / 1e9,
            "Current ratio": ratio,
            "Assets effect USD bn": asset_effect,
            "Liabilities effect USD bn": debt_effect,
            "Working capital change USD bn": asset_effect + debt_effect,
            "Current ratio change": ratio - prior_ratio,
        }
    ).reset_index(drop=True)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
