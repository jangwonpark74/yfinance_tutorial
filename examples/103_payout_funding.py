r"""Can Microsoft fund both its dividend and its buybacks?

An income thesis can survive a cut to buybacks. Which payout actually puts pressure on cash left after investment?

Read annual free cash flow, cash dividends paid and stock repurchases on the same fiscal statement.
Deduct dividends first, then gross repurchases. Keep a missing line different from an observed zero.

Find the year with the smallest cash cushion. Keeping payouts fixed, how large a decline in free cash flow would exhaust it? Use --zero-cash-case to distinguish no transaction from a missing execution price.

A negative cushion means these two uses exceeded that year's free cash flow, not insolvency or a dividend cut. Cash reserves, borrowing, stock issuance and other uses of cash are outside this bridge.

Theory
------
Build a cash bridge before calling a payout sustainable. In a hypothetical year with $12
billion of free cash flow, $4 billion of dividends and $9 billion of repurchases, the
dividend alone leaves $8 billion, yet both payouts together exceed FCF by $1 billion. That
deficit asks where the extra cash came from; it does not prove new debt was issued, because
existing cash could fund it. Gross repurchases also do not measure the net change in shares
outstanding.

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
"""

import sys

import numpy as np
import pandas as pd
import yfinance as yf

import lab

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


def explore(frame):
    fcf = frame["FreeCashFlow"] / 1e9
    # Yahoo presents cash paid as negative. Reject an unexpected sign rather than taking abs().
    dividends = -frame.CashDividendsPaid.where(frame.CashDividendsPaid <= 0) / 1e9
    buybacks = (
        -frame.RepurchaseOfCapitalStock.where(frame.RepurchaseOfCapitalStock <= 0) / 1e9
    )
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
        value = pd.to_numeric(result[name], errors="coerce").astype(float)
        valid = value.ge(0) if minimum_included else value.gt(0)
        return value.where(np.isfinite(value) & valid)

    issue_cash, buy_cash = (usable(name) for name in ("Issue USD m", "Buyback USD m"))
    issue_price, buy_price = (
        usable(name, minimum_included=False) for name in ("Issue USD/share", "Buyback USD/share")
    )
    issued = (issue_cash / issue_price).mask(issue_cash.eq(0), 0.0)
    repurchased = (buy_cash / buy_price).mask(buy_cash.eq(0), 0.0)
    change = issued - repurchased
    ending = usable("Begin shares m") + change
    return result.assign(**{
        "Net cash buyback USD m": buy_cash - issue_cash,
        "Issued shares m": issued,
        "Repurchased shares m": repurchased,
        "Share change m": change,
        "End shares m": ending.where(ending.ge(0) & np.isfinite(ending)),
    })


def share_count_case():
    return share_count_bridge(pd.DataFrame({
        "Case": ["Lower issue price", "Same price", "Higher issue price"],
        "Begin shares m": [100.0] * 3,
        "Issue USD m": [100.0] * 3,
        "Buyback USD m": [100.0] * 3,
        "Issue USD/share": [20.0, 25.0, 40.0],
        "Buyback USD/share": [25.0] * 3,
    }))


def zero_cash_case():
    return share_count_bridge(pd.DataFrame({
        "Case": ["No issuance", "Missing issue price", "Missing issue amount"],
        "Begin shares m": [100.0] * 3,
        "Issue USD m": [0.0, 100.0, None],
        "Buyback USD m": [100.0] * 3,
        "Issue USD/share": [None] * 3,
        "Buyback USD/share": [25.0] * 3,
    }))[["Case", "Net cash buyback USD m", "Issued shares m", "Repurchased shares m", "End shares m"]]


def repurchase_value_case():
    """Use the cash-only share bridge, with unchanged earnings and operating value."""
    cash, start_shares, start_equity, earnings = 100.0, 100.0, 2500.0, 200.0
    rows = share_count_bridge(pd.DataFrame({
        "Case": ["Below intrinsic value", "At intrinsic value", "Above intrinsic value"],
        "Begin shares m": start_shares,
        "Issue USD m": 0.0,
        "Issue USD/share": None,
        "Buyback USD m": cash,
        "Buyback USD/share": [20.0, 25.0, 40.0],
    }))
    rows["Starting EPS USD"] = earnings / start_shares
    rows["Post-buyback EPS USD"] = earnings / rows["End shares m"]
    rows["Starting value USD/share"] = start_equity / start_shares
    rows["Post-buyback value USD/share"] = (start_equity - cash) / rows["End shares m"]
    return rows[[
        "Case", "Buyback USD/share", "End shares m", "Starting EPS USD",
        "Post-buyback EPS USD", "Starting value USD/share", "Post-buyback value USD/share",
    ]]


if __name__ == "__main__":
    if sys.argv[1:] == ["--share-count-case"]:
        print("Original synthetic teaching data | one share class, before fees")
        print(share_count_case().to_string(index=False, float_format=lambda v: f"{v:.2f}"))
    elif sys.argv[1:] == ["--zero-cash-case"]:
        print("Original synthetic teaching data | cash transactions only")
        print(zero_cash_case().to_string(index=False, float_format="{:.2f}".format))
    elif sys.argv[1:] == ["--repurchase-value-case"]:
        print("Original synthetic data: 100 million USD spent; no change to operating earnings.")
        print(repurchase_value_case().to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
