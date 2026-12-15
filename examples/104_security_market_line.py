r"""Compare a CAPM benchmark with realized returns

Does an ETF that is volatile on its own necessarily have a high market beta?

Use SPY as a market proxy. Estimate each ETF’s beta against SPY and compare its historical mean with the CAPM mean at an assumed 2% cash rate.

Check SPY against itself. Then give gold a variable return uncorrelated with SPY and inspect its model premium.

SPY is an equity proxy, not the entire market portfolio. The in-sample gap is not evidence of skill or a tradable alpha.

Theory
------
**Measure sensitivity to the market proxy.** A gold fund might fluctuate widely while moving
very little in response to SPY. Its own standard deviation captures the full variation. Beta
measures the slope of its fitted relationship with SPY.

Use \(\beta_i=\mathrm{Cov}(r_i,r_m)/\mathrm{Var}(r_m)\) and \(\mu_i^{CAPM}=r_f+\beta_i(\mu_m-r_f)\). SPY compared to itself has beta one, so its fitted mean matches its sample mean by construction. A flat market has no identifiable beta.

**Desk check: investigate a residual before calling it alpha.** With a fixed cash rate, `Gap pp` is the annualized intercept of a one-factor excess-return regression on the same observations. SPY's zero gap checks the arithmetic, not the model. For TLT, duration exposure is an omitted candidate driver: test a predeclared rate factor on later dates before treating the equity-model residual as manager skill.
"""

import lab
import modern_portfolio as m
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Compare a CAPM benchmark with realized returns",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    r = m.returns(frame)
    market = r.SPY
    if market.std() <= 1e-12:
        raise ValueError("market proxy has no measurable variation")
    beta = r.cov()["SPY"] / market.var()
    observed = m.YEAR * r.mean()
    fitted = m.CASH + beta * (observed.SPY - m.CASH)
    return q.by_asset(
        {
            "Beta": beta,
            "CAPM mean %": 100 * fitted,
            "Historical mean %": 100 * observed,
            "Gap pp": 100 * (observed - fitted),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
