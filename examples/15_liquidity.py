"""Compare working capital with the current ratio

Can a company show growing working capital while its current ratio falls?

Select current assets and current liabilities on the balance sheet.
Subtract the two balances and scale dollars to billions.
Divide current assets by positive current liabilities. Reconcile the annual change in working capital to changes in both balance-sheet lines.

Make current assets rise by $40 and current liabilities by $35 from $120 and $100 respectively. Explain how the dollar cushion grows while the ratio falls. Then run --timing-case and find which firm needs cash before its bills fall due.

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

In the fictional timing replay, each firm has $20 of cash, $100 of receivables
and $100 of current liabilities: working capital is $20 and the current ratio
is 1.20 for both. A $70 bill comes due on day 7 and another $30 on day 30.
With collection on day 5, the first firm never runs short. With collection on
day 20, the second has a $50 funding gap at day 7 even though both finish with
$20 on day 30. A negative balance here is a projected shortfall before financing,
not an assumed overdraft or completed payment. This scenario excludes all other
flows and assumes full collection on the stated day. It uses a separate payment
schedule, not payment dates inferred from Yahoo's balance sheet.
"""

import sys

import pandas as pd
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


def timing_case():
    """Exact-dollar, end-of-day scenario with no financing or other flows."""
    cash, receivables = 20, 100
    bills = {7: 70, 30: 30}
    liabilities = sum(bills.values())
    snapshots, ledger = [], []
    for name, collection_day in (("Early collection", 5), ("Late collection", 20)):
        balance, peak_shortfall = cash, 0
        for day in sorted({collection_day, *bills}):
            receipts = receivables if day == collection_day else 0
            due = bills.get(day, 0)
            balance += receipts - due
            shortfall = max(0, -balance)
            peak_shortfall = max(peak_shortfall, shortfall)
            ledger.append((name, day, receipts, due, balance, shortfall))
        snapshots.append((
            name, cash + receivables - liabilities, (cash + receivables) / liabilities,
            peak_shortfall, balance,
        ))
    return (
        pd.DataFrame(snapshots, columns=[
            "Case", "Working capital $", "Current ratio", "Peak funding gap $", "Day 30 cash $",
        ]),
        pd.DataFrame(ledger, columns=[
            "Case", "Day", "Received $", "Due $", "Before financing $", "Funding gap $",
        ]),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--timing-case"]:
        summary, ledger = timing_case()
        print(summary.to_string(index=False, float_format="{:.2f}".format))
        print(ledger.to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
