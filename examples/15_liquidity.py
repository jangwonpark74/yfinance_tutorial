"""Compare working capital with the current ratio

Can a company show growing working capital while its current ratio falls?

Select current assets and current liabilities on the balance sheet.
Subtract the two balances and scale dollars to billions.
Divide current assets by positive current liabilities. Reconcile the annual change in working capital to changes in both balance-sheet lines.

Make current assets rise by $40 and current liabilities by $35 from $120 and $100 respectively. Explain how the dollar cushion grows while the ratio falls. Then run --timing-case and find which firm needs cash before its bills fall due.

This is a balance-sheet snapshot, not a cash-flow forecast or a guarantee that assets can be sold quickly.

Theory
------
**Start with one balance sheet.** Could a company have a bigger cushion in dollars but less cover
for each dollar of bills? With $120 in current assets and $100 in current liabilities, it has $20
left over and $1.20 of assets per dollar owed. With $160 and $135, it has $25 left over but only
about $1.185 per dollar owed. The dollar cushion is working capital; the coverage multiple is the
current ratio, which needs a positive liability balance. Neither tells you whether customers will
pay before the bills fall due.

To explain the dollar change, add the change in current assets and subtract the change in current
liabilities. Match only the same fiscal month and day one year earlier in this fixed-year-end
example. If either balance is unavailable or the fiscal date changes, do not turn the difference
into an annual bridge. This bridge reconciles two balance sheets; it is not a statement of cash
flows.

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

import lab
import pandas as pd
import yfinance as yf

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
    assets = balances["CurrentAssets"]
    liabilities = balances["CurrentLiabilities"]

    working_capital = assets - liabilities
    current_ratio = assets / liabilities.where(liabilities > 0)
    snapshot = data.index.to_frame(name="Fiscal end")
    snapshot["Working capital USD bn"] = working_capital / 1e9
    snapshot["Current ratio"] = current_ratio
    return snapshot.join(annual_bridge(balances, current_ratio)).reset_index(drop=True)


def annual_bridge(balances, current_ratio):
    """Compare each balance sheet with the exact same fiscal date a year earlier."""
    prior_dates = [f"{int(day[:4]) - 1:04d}{day[4:]}" for day in balances.index]
    prior = balances.reindex(prior_dates).set_axis(balances.index)
    comparable = balances.notna().all(axis=1) & prior.notna().all(axis=1)
    asset_effect = ((balances["CurrentAssets"] - prior["CurrentAssets"]) / 1e9).where(
        comparable
    )
    liability_effect = (
        (prior["CurrentLiabilities"] - balances["CurrentLiabilities"]) / 1e9
    ).where(comparable)
    prior_ratio = prior["CurrentAssets"] / prior["CurrentLiabilities"].where(
        prior["CurrentLiabilities"] > 0
    )
    return pd.DataFrame(
        {
            "Assets effect USD bn": asset_effect,
            "Liabilities effect USD bn": liability_effect,
            "Working capital change USD bn": asset_effect + liability_effect,
            "Current ratio change": current_ratio - prior_ratio,
        }
    )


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
        snapshots.append(
            (
                name,
                cash + receivables - liabilities,
                (cash + receivables) / liabilities,
                peak_shortfall,
                balance,
            )
        )
    return (
        pd.DataFrame(
            snapshots,
            columns=[
                "Case",
                "Working capital $",
                "Current ratio",
                "Peak funding gap $",
                "Day 30 cash $",
            ],
        ),
        pd.DataFrame(
            ledger,
            columns=[
                "Case",
                "Day",
                "Received $",
                "Due $",
                "Before financing $",
                "Funding gap $",
            ],
        ),
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--timing-case"]:
        summary, ledger = timing_case()
        print(summary.to_string(index=False, float_format="{:.2f}".format))
        print(ledger.to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
