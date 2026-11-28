"""What would have to be true for MSFT to be worth more?

Separate two ways a valuation thesis can fail: earnings disappoint, or investors pay less for each dollar of earnings.

Use the low, mean and high normalized EPS estimates for the same next fiscal year.
Pair them with assumed P/E multiples of 20, 25 and 30. Compare the resulting prices with the observed close and calculate the EPS needed just to match it.

Hold EPS at the mean in all three cases. How much of the original spread was due to the change in multiple rather than the analyst estimates?

The multiples are teaching assumptions, not analyst targets. The cases have no assigned probabilities or holding period; price gaps exclude dividends and costs and are not expected returns.

Theory
------
A scenario price is the product of two distinct inputs: prospective earnings per share and
the price investors might pay per dollar of those earnings. Reverse the calculation to
interrogate the assumption. At a $100 close and an assumed 25× multiple, break-even EPS is
$4; $5 would imply $125, or 25% price upside before dividends. The bull row raises both EPS
and the multiple. It is a joint scenario, not a probability-weighted expected price.
"""

from math import isfinite

import pandas as pd

import lab
from equity_input import snapshot

CAPABILITY = (
    "get_earnings_estimate + scenario P/E",
    "Bear/base/bull valuation and break-even EPS",
    2,
)


def fetch():
    return pd.DataFrame([snapshot("MSFT")])


def explore(frame):
    if len(frame) != 1:
        raise ValueError("need exactly one MSFT valuation snapshot")
    row = frame.iloc[0]
    close = row["Close"]
    if pd.isna(close) or not isfinite(close) or close <= 0:
        raise ValueError("need a positive MSFT close")
    cases = []
    for name, field, multiple in [
        ("Bear", "low", 20),
        ("Base", "avg", 25),
        ("Bull", "high", 30),
    ]:
        eps = row[field]
        implied = eps * multiple if pd.notna(eps) and isfinite(eps) and eps > 0 else float("nan")
        cases.append(
            {
                "Case": name,
                "Session": row["Session"],
                "Close USD": close,
                "FY+1 EPS USD": eps,
                "Assumed P/E": multiple,
                "Break-even EPS USD": close / multiple,
                "Implied USD": implied,
                "Price gap %": 100 * (implied / close - 1),
            }
        )
    return pd.DataFrame(cases)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
