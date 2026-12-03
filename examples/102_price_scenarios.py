r"""What would have to be true for MSFT to be worth more?

Separate two ways a valuation thesis can fail: earnings disappoint, or investors pay less for each dollar of earnings.

Use one dated MSFT snapshot whose price and normalized next-fiscal-year EPS are both labeled in USD.
Pair them with assumed P/E multiples of 20, 25 and 30. Compare the resulting prices with the observed close and calculate the EPS needed just to match it.

Reconcile each scenario's distance from base into an EPS effect, a multiple effect,
and their interaction. Why do the two isolated changes not always add up?

The multiples are teaching assumptions, not analyst targets. The cases have no assigned probabilities or holding period; price gaps exclude dividends and costs and are not expected returns.

Theory
------
A scenario price answers a conditional question: if the company earned this much per share, and
investors paid this much for each earnings dollar, what would a share cost? At a $100 market price
and an assumed multiple of 25, it takes $4 of earnings per share to justify that price. At $5 the
same multiple gives $125, a 25% price gain before dividends. The bull case changes both assumptions
together. It tells you what combination would produce that outcome, not how likely the outcome is.

Use the base EPS and 25× as references. The EPS effect changes only EPS, the multiple
effect changes only P/E, and the interaction is the change in EPS times the change in
P/E. For a 4 USD base EPS, moving to 5 USD and 30× lifts scenario value from 100
to 150 USD: 25 USD from earnings, 20 USD from the multiple and 5 USD from the
interaction. The terms are measured against the base scenario, not the market close.
Without usable base earnings there is no bridge; valid joint scenario prices can
still be reported independently.

Check the ordering before naming the cases. Among usable positive estimates,
the reported low, average and high must be in ascending order; equal values
are allowed. For instance, a field labeled low containing $10 and a field
labeled high containing $2 would give a $200 “bear” value and a $60 “bull”
value under the assumed multiples. Reject that inconsistent input rather
than sorting or relabeling the source fields. An unavailable estimate stays
blank in the calculations; it does not invalidate the other cases or excuse
reversed endpoints. A status flag is not a dollar amount. If the close is a
flag, reject the comparison instead of calculating gaps from a fictitious price.

The snapshot labels are part of the calculation. A current-year EPS may be
numerically plausible but cannot be called next-year EPS. Pairing a non-USD EPS
with a USD close makes the price-gap comparison meaningless. Reject a different
ticker, a missing or incompatible horizon or basis, or an invalid price date.
Valid labels document the intended inputs; they do not establish when consensus
was first available or make the snapshot point-in-time evidence.

Run python examples/102_price_scenarios.py --joint-case for a separate
fictional valuation. EPS is either 4 or 6 USD with equal probability, and
the multiple is either 20 or 30, also with equal probability. Pair low
with low and high with high to get a weighted mean price of 130 USD;
pair them oppositely to get 120 USD; make all four pairs equally likely
to get 125 USD. The average EPS and multiple never change. If \(E\) is
EPS and \(M\) the multiple, \(\mathbb{E}[EM]=\mathbb{E}[E]\mathbb{E}[M]+\operatorname{Cov}(E,M)\).
The product of the means is 125 USD in every row, and the covariance
adds 5 USD, subtracts 5 USD, or adds nothing, respectively.

Relative to an invented 125 USD close, the weighted chances of a price
strictly below the close are 50%, 100%, and 75% respectively. These are
consequences of the joint probabilities stipulated for this exercise, not
estimates of an actual stock’s downside odds. The default MSFT comparison
remains an unweighted sensitivity.
"""

import sys
from math import isfinite

import lab
import pandas as pd
from equity_input import positive_amount, snapshot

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
    for field, expected in (
        ("Ticker", "MSFT"),
        ("Horizon", "+1y"),
        ("Basis", "normalized USD"),
    ):
        if field not in frame or not frame[field].eq(expected).fillna(False).all():
            raise ValueError("need MSFT, FY+1 horizon and normalized USD basis")
    if "Session" not in frame or not lab.valid_session_dates(frame["Session"]).all():
        raise ValueError("need a valid price session in YYYY-MM-DD format")
    row = frame.iloc[0]
    close = positive_amount(row["Close"])
    if not isfinite(close):
        raise ValueError("need a positive MSFT close")
    base_multiple = 25
    eps_by_field = {
        field: positive_amount(row[field]) for field in ("low", "avg", "high")
    }
    known_eps = [eps for eps in eps_by_field.values() if isfinite(eps)]
    if known_eps != sorted(known_eps):
        raise ValueError("usable EPS must satisfy low <= average <= high")
    base_eps = eps_by_field["avg"]
    cases = []
    for name, field, multiple in [
        ("Bear", "low", 20),
        ("Base", "avg", base_multiple),
        ("Bull", "high", 30),
    ]:
        eps = row[field]
        clean_eps = eps_by_field[field]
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


def joint_case():
    """Change the joint state probabilities while holding both marginals fixed."""
    price = 125
    states = pd.DataFrame(
        {
            "EPS USD": [4, 4, 6, 6],
            "P/E": [20, 30, 20, 30],
            "Move together": [0.5, 0, 0, 0.5],
            "Move oppositely": [0, 0.5, 0.5, 0],
            "Independent": [0.25] * 4,
        }
    )
    eps = states["EPS USD"]
    multiple = states["P/E"]
    implied = eps * multiple
    states.insert(2, "Implied USD", implied)

    rows = []
    for label in ("Move together", "Move oppositely", "Independent"):
        weight = states[label]
        mean_eps, mean_multiple = weight @ eps, weight @ multiple
        product = mean_eps * mean_multiple
        covariance = weight @ ((eps - mean_eps) * (multiple - mean_multiple))
        rows.append(
            (
                label,
                mean_eps,
                mean_multiple,
                product,
                covariance,
                weight @ implied,
                100 * weight[implied.lt(price)].sum(),
            )
        )
    summary = pd.DataFrame(
        rows,
        columns=[
            "Pairing",
            "Mean EPS USD",
            "Mean P/E",
            "Product of means USD",
            "Covariance USD",
            "Weighted price USD",
            "Below close %",
        ],
    )
    return states, summary


if __name__ == "__main__":
    if sys.argv[1:] == ["--joint-case"]:
        states, summary = joint_case()
        print(
            "Original synthetic data: given joint probabilities; reference close 125 USD."
        )
        print(states.to_string(index=False, float_format="{:.2f}".format))
        print()
        print(summary.to_string(index=False, float_format="{:.2f}".format))
    else:
        lab.run(__file__, fetch, explore)
