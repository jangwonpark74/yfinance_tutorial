"""Compare EPS on the same basis

How different are GAAP and normalized analyst estimates for the very same period?

Request AMZN analyst earnings estimates twice, explicitly setting methodology to gaap and normalized.
Align the consensus avg columns by fiscal period. 0q and +1q are the current and next quarters; 0y and +1y are the current and next fiscal years.
Subtract GAAP EPS from normalized EPS only when both are available. Read the sign before interpreting the difference.

Which period has the largest absolute gap? Why would comparing a GAAP current-year EPS to a normalized next-year EPS be misleading?

These are changing analyst estimates, not reported earnings. Missing coverage is not zero EPS; do not fill either estimate with zero.

Theory
------
The subtraction isolates a difference in the definition of earnings, provided the company,
fiscal horizon and currency match. If normalized EPS is $1.20 and GAAP EPS is $1.00, the gap
is $0.20 per share, not a 20-point change in a profit margin. Even a large gap between
consensus figures cannot identify which expense was excluded: that requires the
reconciliation and, potentially, the composition of the two analyst groups.
"""

import pandas as pd
import yfinance as yf
import lab


def fetch():
    stock = yf.Ticker("AMZN")
    columns = {}
    for basis in ("gaap", "normalized"):
        estimates = stock.get_earnings_estimate(methodology=basis)
        columns[basis] = estimates.reindex(columns=["avg"])["avg"]
    return lab.check(pd.DataFrame(columns)).rename_axis("Period").reset_index()


def explore(frame):
    return frame.assign(
        **{"Normalized minus GAAP": frame["normalized"] - frame["gaap"]}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
