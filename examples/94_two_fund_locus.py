r"""Trace the stock–bond opportunity set

Why does average return follow a straight line in stock weight while risk can bend?

Hold no gold. Sweep the SPY fraction from 0% to 100% against TLT and evaluate both annualized moments at every grid point.

Find the two endpoints. Compare the volatility halfway between them with the average of the endpoint volatilities.

These are gross sample estimates for daily-reset weights; the points include inefficient mixes.

Theory
------
**Move one dollar at a time.** A fixed shift from bonds to stocks always changes the portfolio
mean by the same amount. Its effect on variance depends on how much you already hold in each
asset and how their returns move together.

With stock fraction x, \(\mu_p=x\mu_s+(1-x)\mu_b\), but \(\sigma_p^2=x^2\sigma_s^2+(1-x)^2\sigma_b^2+2x(1-x)\sigma_{sb}\). The table traces the entire two-fund set, not just its efficient branch.

**Desk check: locate the bottom of the curve without the grid.** Differentiate variance with respect to stock weight. The continuous minimum is \(x=(\sigma_b^2-\sigma_{sb})/(\sigma_s^2+\sigma_b^2-2\sigma_{sb})\), clipped to the long-only interval when the denominator is positive. At 20% stock risk, 10% bond risk and zero correlation it is 20% stock, not 50%. The denominator is the variance of stock return minus bond return; when it is zero, switching weights cannot change volatility.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download · Adj Close", "Trace the stock–bond opportunity set", 3)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    g = m.grid(m.returns(frame))
    edge = g[g.GLD == 0].sort_values("SPY")
    return pd.DataFrame([m.report(row) for _, row in edge.iterrows()])


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
