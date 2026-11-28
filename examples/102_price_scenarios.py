"""What would have to be true for MSFT to be worth more?

Separate two ways a valuation thesis can fail: earnings disappoint, or investors pay less for each dollar of earnings.

Use the low, mean and high normalized EPS estimates for the same next fiscal year.
Pair them with assumed P/E multiples of 20, 25 and 30. Compare the resulting prices with the observed close and calculate the EPS needed just to match it.

Reconcile each scenario's distance from base into an EPS effect, a multiple effect,
and their interaction. Why do the two isolated changes not always add up?

The multiples are teaching assumptions, not analyst targets. The cases have no assigned probabilities or holding period; price gaps exclude dividends and costs and are not expected returns.

Theory
------
A scenario price is the product of two distinct inputs: prospective earnings per share and
the price investors might pay per dollar of those earnings. Reverse the calculation to
interrogate the assumption. At a $100 close and an assumed 25× multiple, break-even EPS is
$4; $5 would imply $125, or 25% price upside before dividends. The bull row raises both EPS
and the multiple. It is a joint scenario, not a probability-weighted expected price.

Use the base EPS and 25× as references. The EPS effect changes only EPS, the multiple
effect changes only P/E, and the interaction is the change in EPS times the change in
P/E. For a 4 USD base EPS, moving to 5 USD and 30× lifts scenario value from 100
to 150 USD: 25 USD from earnings, 20 USD from the multiple and 5 USD from the
interaction. The terms are measured against the base scenario, not the market close.
Without usable base earnings there is no bridge; valid joint scenario prices can
still be reported independently.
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
    base_multiple = 25
    base_eps = positive_eps(row["avg"])
    cases = []
    for name, field, multiple in [
        ("Bear", "low", 20),
        ("Base", "avg", base_multiple),
        ("Bull", "high", 30),
    ]:
        eps = row[field]
        clean_eps = positive_eps(eps)
        implied = clean_eps * multiple
        eps_change = clean_eps - base_eps
        multiple_change = multiple - base_multiple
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
                "EPS effect USD": eps_change * base_multiple,
                "Multiple effect USD": multiple_change * base_eps,
                "Interaction USD": eps_change * multiple_change,
                "Change from base USD": implied - base_eps * base_multiple,
            }
        )
    return pd.DataFrame(cases)


def positive_eps(value):
    return value if pd.notna(value) and isfinite(value) and value > 0 else float("nan")


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
