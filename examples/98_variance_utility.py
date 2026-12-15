r"""Put a price on variance

Can two investors agree about every ETF and still rationally choose different mixes?

Score every grid mix with annual arithmetic mean minus half its annual variance times risk aversion. Compare the winners for coefficients 1, 4 and 16.

Increase aversion while leaving the data fixed. Check whether the volatility of the chosen mix ever increases.

Utility is a model of preferences, not a dollar profit or a guarantee. The calculation uses decimal returns, not percent-scaled inputs.

Theory
------
**Express the risk penalty in return units.** For a portfolio with 20% volatility, variance is
0.04 in decimal units. A risk aversion coefficient of 2 gives a penalty of four percentage
points. Subtract that from an 8% estimated return to get a score of 4%.

The score is \(U=\mu_p-A\sigma_p^2/2\). As A rises, the relative penalty grows faster for higher-variance candidates. Different portfolios can tie, and a small change of preference need not move a discrete grid solution.

**Desk check: quote an indifference price.** With aversion four, switching from 10% to 15% annual volatility costs \(4(0.15^2-0.10^2)/2=0.025\) in utility. The riskier book needs 2.5 additional percentage points of annual mean just to break even on this criterion. That is a hurdle for comparing two estimates, not a prediction that the market will pay it.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download · Adj Close", "Put a price on variance", 3)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    g = m.grid(m.returns(frame))
    rows = []
    for a in (1, 4, 16):
        best = m.preference(g, a)
        rows.append(
            {
                "Aversion": a,
                **m.report(best),
                "Utility %": 100 * (best["mean"] - a * best["var"] / 2),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
