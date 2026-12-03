r"""Can Microsoft fund both its dividend and its buybacks?

An income thesis can survive a cut to buybacks. Which payout actually puts pressure on cash left after investment?

Read annual free cash flow, cash dividends paid and stock repurchases on the same fiscal statement.
Deduct dividends first, then gross repurchases. Keep a missing line different from an observed zero.

Find the year with the smallest cash cushion. Keeping payouts fixed, how large a decline in free cash flow would exhaust it? Use --zero-cash-case to distinguish no transaction from a missing execution price.

A negative cushion means these two uses exceeded that year's free cash flow, not insolvency or a dividend cut. Cash reserves, borrowing, stock issuance and other uses of cash are outside this bridge.

Theory
------
Could this year's free cash flow cover both kinds of shareholder payout? Start with $12 billion, pay
$4 billion in dividends, and $8 billion remains. If the company also spends $9 billion buying back
shares, the two payouts together exceed the year's free cash flow by $1 billion. That is a funding
question, not proof of new borrowing: the company could have spent cash it already held. Buyback
spending alone also can't tell you whether shares outstanding fell; the company may have issued
shares too.

A blank, unreadable or nonfinite statement amount is unknown, not zero.
A true/false flag is not an amount, share count or execution price. For example,
a 40 million USD buyback at 20 USD retires two million shares. Replacing
the price with a true/false flag leaves the cash spent known but the share
change unknown; interpreting True as 1 USD would falsely retire 40 million shares.
Negative free cash flow is legitimate. The selected Yahoo payout rows record
cash paid with a negative sign, so a positive payout entry is withheld rather
than flipped. If buybacks are unknown but free cash flow and dividends are
known, the dividend-only cushion is still reportable; the final cushion is not.

Run python examples/103_payout_funding.py --share-count-case to compare identical
cash amounts with different issue and repurchase prices. Issuing 100 million USD
at 20 USD per share adds five million shares. Spending the same amount buying
shares at 25 USD removes four million, so the outstanding count rises by one
million despite zero net cash buyback. A higher issue price can reverse the
share-count effect. These invented transactions ignore fees, employee equity,
conversions and other changes. Never infer dilution solely from a cash-flow line;
use the actual outstanding share reconciliation for the same share class.

A confirmed zero cash transaction implies zero shares for that leg of the toy
cash-only ledger, even with no price. A positive transaction amount without a
usable price is different: net cash can be known while that leg's share count
and the ending balance are not. A missing amount is not a confirmed zero. Stock
issued for noncash compensation or a conversion is outside this cash-only case.

Run python examples/103_payout_funding.py --repurchase-value-case. In a
fictional buyback-only company, total intrinsic equity value is 2,500 million
USD (25 USD per share), with 100 million shares and 200 million USD of
unchanged annual earnings. Spend 100 million USD of idle cash. At an execution
price of 40 USD, EPS rises from 2.00 to 2.05 USD, yet the remaining intrinsic
value per share falls to 24.62 USD. Buying at 20 USD instead raises both;
buying at 25 USD leaves intrinsic value per share unchanged.

For starting equity value \(V\), shares \(N\), cash spent \(C\) and purchase
price \(P\), the post-buyback value per share in this model is
\((V-C)/(N-C/P)\). EPS uses a different numerator and can rise in all three
cases. This assumes no change to operating value or earnings, ignores taxes,
fees and interest on the cash, and uses a full-period post-buyback share
count for illustration, not reported weighted-average EPS. Estimated intrinsic
value is an assumption, not an observable execution price.

Run python examples/103_payout_funding.py --eps-timing-case to replace
that full-period proxy with a dated basic EPS denominator. In a fictional
365-day year, start with 100 million ordinary shares and 200 million USD of
earnings attributable to ordinary holders. Each path issues 10 million
shares, repurchases 15 million and ends with 95 million. April 1 and October 1
divide the year into 90, 183 and 92 days. Count the changed shares beginning
on the supplied effective date. If segment \(j\) has \(N_j\) shares for
\(d_j\) days, the weighted average is \(\sum_j N_jd_j/\sum_j d_j\).

Issuance first gives 103.753 million average shares and 1.928 USD basic EPS;
buyback first gives 91.219 million and 2.193 USD. Both would show 2.105 USD
if you mistakenly used year-end shares as the annual denominator. The
no-transaction baseline is 2.000 USD. This is a one-class cash transaction
example, not diluted EPS or guidance for determining effective dates of
actual corporate actions. The reference is AASB 133 paragraphs 19–21.
"""

import sys
from datetime import date

import lab
import numpy as np
import pandas as pd
import yfinance as yf

CAPABILITY = (
    "get_cash_flow + payout bridge",
    "Annual cash remaining after shareholder payouts",
    2,
)


def fetch():
    statement = lab.check(yf.Ticker("MSFT").get_cash_flow(freq="yearly"))
    fields = ["FreeCashFlow", "CashDividendsPaid", "RepurchaseOfCapitalStock"]
    observed = statement.reindex(fields).T.dropna(how="all").sort_index(ascending=False)
    return lab.dated(observed).rename(columns={"Date": "Fiscal end"})


def numeric_amount(column):
    """Parse reported numbers without converting status flags to 0 or 1."""
    return pd.to_numeric(column.mask(column.map(pd.api.types.is_bool)), errors="coerce")


def explore(frame):
    fields = ["FreeCashFlow", "CashDividendsPaid", "RepurchaseOfCapitalStock"]
    amounts = frame.reindex(columns=fields).apply(numeric_amount)
    amounts = amounts.where(np.isfinite(amounts)) / 1e9
    fcf, dividends, buybacks = (amounts[field] for field in fields)
    # Yahoo presents cash paid as negative. Mask the opposite sign, not abs().
    dividends = -dividends.where(dividends.le(0))
    buybacks = -buybacks.where(buybacks.le(0))
    return frame[["Fiscal end"]].assign(
        **{
            "FCF USD bn": fcf,
            "Dividends USD bn": dividends,
            "Buybacks USD bn": buybacks,
            "After dividend USD bn": fcf - dividends,
            "Cash left USD bn": fcf - dividends - buybacks,
        }
    )


def share_count_bridge(frame):
    """Keep the cash and share ledgers separate. Amounts and shares are in millions."""
    result = frame.copy()

    def usable(name, *, minimum_included=True):
        value = numeric_amount(result[name]).astype(float)
        valid = value.ge(0) if minimum_included else value.gt(0)
        return value.where(np.isfinite(value) & valid)

    issue_cash, buy_cash = (usable(name) for name in ("Issue USD m", "Buyback USD m"))
    issue_price, buy_price = (
        usable(name, minimum_included=False)
        for name in ("Issue USD/share", "Buyback USD/share")
    )
    issued = (issue_cash / issue_price).mask(issue_cash.eq(0), 0.0)
    repurchased = (buy_cash / buy_price).mask(buy_cash.eq(0), 0.0)
    change = issued - repurchased
    ending = usable("Begin shares m") + change
    return result.assign(
        **{
            "Net cash buyback USD m": buy_cash - issue_cash,
            "Issued shares m": issued,
            "Repurchased shares m": repurchased,
            "Share change m": change,
            "End shares m": ending.where(ending.ge(0) & np.isfinite(ending)),
        }
    )


def share_count_case():
    return share_count_bridge(
        pd.DataFrame(
            {
                "Case": ["Lower issue price", "Same price", "Higher issue price"],
                "Begin shares m": [100.0] * 3,
                "Issue USD m": [100.0] * 3,
                "Buyback USD m": [100.0] * 3,
                "Issue USD/share": [20.0, 25.0, 40.0],
                "Buyback USD/share": [25.0] * 3,
            }
        )
    )


def zero_cash_case():
    return share_count_bridge(
        pd.DataFrame(
            {
                "Case": ["No issuance", "Missing issue price", "Missing issue amount"],
                "Begin shares m": [100.0] * 3,
                "Issue USD m": [0.0, 100.0, None],
                "Buyback USD m": [100.0] * 3,
                "Issue USD/share": [None] * 3,
                "Buyback USD/share": [25.0] * 3,
            }
        )
    )[
        [
            "Case",
            "Net cash buyback USD m",
            "Issued shares m",
            "Repurchased shares m",
            "End shares m",
        ]
    ]


def repurchase_value_case():
    """Use the cash-only share bridge, with unchanged earnings and operating value."""
    cash, start_shares, start_equity, earnings = 100.0, 100.0, 2500.0, 200.0
    rows = share_count_bridge(
        pd.DataFrame(
            {
                "Case": [
                    "Below intrinsic value",
                    "At intrinsic value",
                    "Above intrinsic value",
                ],
                "Begin shares m": start_shares,
                "Issue USD m": 0.0,
                "Issue USD/share": None,
                "Buyback USD m": cash,
                "Buyback USD/share": [20.0, 25.0, 40.0],
            }
        )
    )
    rows["Starting EPS USD"] = earnings / start_shares
    rows["Post-buyback EPS USD"] = earnings / rows["End shares m"]
    rows["Starting value USD/share"] = start_equity / start_shares
    rows["Post-buyback value USD/share"] = (start_equity - cash) / rows["End shares m"]
    return rows[
        [
            "Case",
            "Buyback USD/share",
            "End shares m",
            "Starting EPS USD",
            "Post-buyback EPS USD",
            "Starting value USD/share",
            "Post-buyback value USD/share",
        ]
    ]


def share_segments(start, end, opening_shares, changes):
    """Segment calendar-day outstanding shares on [start, end)."""
    changes = sorted(changes)
    dates = [effective for effective, _ in changes]
    if (
        not start < end
        or len(set(dates)) != len(dates)
        or any(not start <= day < end for day in dates)
    ):
        raise ValueError(
            "need distinct effective dates within a positive reporting period"
        )
    records, cursor, outstanding = [], start, opening_shares
    for effective, change in [*changes, (end, 0)]:
        if not np.isfinite(outstanding) or outstanding <= 0:
            raise ValueError("need positive finite shares in every segment")
        if effective > cursor:
            days = (effective - cursor).days
            records.append((cursor, effective, days, outstanding, days * outstanding))
        cursor, outstanding = effective, outstanding + change
    return pd.DataFrame(
        records,
        columns=[
            "From inclusive",
            "Through exclusive",
            "Days",
            "Shares m",
            "Share-days m",
        ],
    )


def eps_timing_case():
    start, end = date(2027, 1, 1), date(2028, 1, 1)
    april, october = date(2027, 4, 1), date(2027, 10, 1)
    segments, rows = [], []
    for case, changes in (
        ("No transactions", []),
        ("Issue first", [(april, 10), (october, -15)]),
        ("Repurchase first", [(april, -15), (october, 10)]),
    ):
        path = share_segments(start, end, 100, changes)
        segments.append(path.assign(Case=case))
        share_days = path["Share-days m"].sum()
        average = share_days / path["Days"].sum()
        ending = path["Shares m"].iloc[-1]
        rows.append((case, share_days, ending, average, 200 / average, 200 / ending))
    return pd.concat(segments, ignore_index=True), pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Share-days m",
            "Ending shares m",
            "Weighted shares m",
            "Basic EPS USD",
            "Ending-share EPS proxy USD",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--share-count-case"]:
        print("Original synthetic teaching data | one share class, before fees")
        print(
            share_count_case().to_string(index=False, float_format=lambda v: f"{v:.2f}")
        )
    elif sys.argv[1:] == ["--zero-cash-case"]:
        print("Original synthetic teaching data | cash transactions only")
        print(zero_cash_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--repurchase-value-case"]:
        print(
            "Original synthetic data: 100 million USD spent; no change to operating earnings."
        )
        print(
            repurchase_value_case().to_string(index=False, float_format="{:.2f}".format)
        )
    elif sys.argv[1:] == ["--eps-timing-case"]:
        segments, summary = eps_timing_case()
        print(
            "Original synthetic data: 200 million USD earnings; one ordinary share class."
        )
        print(segments.to_string(index=False))
        print()
        print(summary.to_string(index=False, float_format="{:.6f}".format))
    else:
        lab.run(__file__, fetch, explore)
