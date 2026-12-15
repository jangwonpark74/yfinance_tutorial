r"""Separate fund choice from client risk tolerance

Can cautious and adventurous investors use the same risky fund?

Choose the best positive slope once. For each client maximize mean–variance utility along that line and constrain the risky fraction to the interval from zero to one.

Compare two clients who hold different cash balances. Divide each ETF weight by the total risky weight; are the risky proportions different?

Separation requires the same beliefs, opportunity set and cash rate. A binding no-borrowing rule may make two clients look identical.

Theory
------
**Choose the risky mix, then size it.** Once the fund is fixed, the investor chooses a point
on its capital allocation line. Before applying any borrowing constraint, the preferred
fraction is \(y^*=(\mu_T-r_f)/(A\sigma_T^2)\). A larger risk aversion coefficient A reduces
exposure for a positive premium.

A client who would borrow to buy more instead stops at 100% risky. Another may hold mostly cash. They can disagree about size while agreeing about the proportions within the risky sleeve. If there is no positive premium, both stay in cash.

**Desk check: does clipping the loan solve the mandate?** Not always. `Line utility %` scores the cash-plus-tangency mix after the no-borrowing limit. `Best fully invested utility %` scores the best all-risk grid mix at the same aversion. If the second is higher, there is a concrete unlevered alternative to the common fund. If it is lower, that comparison alone does not rule out other partially invested mixes. Both scores are mean minus a variance penalty, not realized returns.
"""

import lab
import modern_portfolio as m
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Separate fund choice from client risk tolerance",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    grid = m.grid(m.returns(frame))
    fund = m.tangency(grid)
    rows = []
    for a in (2, 8, 32):
        share = (
            np.clip((fund["mean"] - m.CASH) / (a * fund["var"]), 0, 1)
            if fund is not None
            else 0
        )
        mix = m.cash_mix(fund, share)
        alternative = m.preference(grid, a)  # no cash, no borrowing
        rows.append(
            {
                "Aversion": a,
                **mix,
                "Line utility %": mix["Mean %"]
                - 100 * a / 2 * (mix["Vol %"] / 100) ** 2,
                "Best fully invested utility %": 100
                * (alternative["mean"] - a * alternative["var"] / 2),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
