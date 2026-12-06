"""Compare EPS on the same basis

How different are GAAP and normalized analyst estimates at the same reported horizon?

Request AMZN analyst earnings estimates twice, explicitly setting methodology to gaap and normalized.
Match the consensus averages by reported horizon. 0q and +1q label the current and next quarters; 0y and +1y label the current and next fiscal years.
Subtract GAAP EPS from normalized EPS when both are available. For live inputs, first check the two reported currencies agree.

Which period has the largest absolute gap? Why would comparing a GAAP current-year EPS to a normalized next-year EPS be misleading?

These are changing analyst estimates, not reported earnings. Missing coverage is not zero EPS; do not fill either estimate with zero.

Theory
------
Imagine two estimates of the same company's profit for the same quarter. One uses standard
accounting rules (GAAP); the other adjusts earnings to remove items considered unusual. If
normalized earnings per share are $1.20 and GAAP earnings per share are $1.00, the difference is
$0.20 per share. It is not a change in sales margin.

Match the company, period and currency first. The gap alone cannot tell you which expense was
removed or whether it will recur. For that you need the earnings reconciliation, and it matters
whether the same analysts supplied both estimates.

A comparison of $1.00 against €2.00 is not a $1.00 EPS gap. For live inputs,
keep both reported amounts but withhold the difference if either currency
is missing or the two differ. The archived sample records no currency
fields, so its arithmetic cannot verify matching units. Similarly,
the API exposes relative horizon labels, not independently matched fiscal
end dates. Two separate requests that straddle a fiscal rollover could
refer to different quarters under the same label.
"""

import lab
import pandas as pd
import yfinance as yf


def fetch():
    stock = yf.Ticker("AMZN")
    columns, currencies = {}, {}
    for basis in ("gaap", "normalized"):
        estimates = stock.get_earnings_estimate(methodology=basis)
        fields = estimates.reindex(columns=["avg", "currency"])
        columns[basis] = fields["avg"]
        currencies[f"{basis} currency"] = fields["currency"]
    known = lab.check(pd.DataFrame(columns))
    return known.join(pd.DataFrame(currencies)).rename_axis("Period").reset_index()


def explore(frame):
    difference = frame["normalized"] - frame["gaap"]
    currency_fields = ["gaap currency", "normalized currency"]
    if set(currency_fields).intersection(frame.columns):
        gaap, normalized = (
            frame.reindex(columns=currency_fields)[name].astype("string")
            for name in currency_fields
        )
        known = gaap.str.fullmatch("[A-Za-z]{3}", na=False) & normalized.str.fullmatch(
            "[A-Za-z]{3}", na=False
        )
        same = gaap.eq(normalized).fillna(False)
        check = pd.Series("Same reported currency", index=frame.index)
        check = check.mask(~same, "Reported currencies differ").mask(
            ~known, "Currency unavailable"
        )
        frame = frame.assign(**{"Currency check": check})
        difference = difference.where(known & same)
    return frame.assign(**{"Normalized minus GAAP": difference})


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
