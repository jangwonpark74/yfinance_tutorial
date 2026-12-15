r"""Mix a risky fund with cash

What does a 50% cash allocation do to expected return and volatility?

Fix the risky fund from the 2% cash-rate search. Put none, one quarter, one half, three quarters or all of the account in it.

Compare half-risky with all-risky. Check what halves: total mean, excess mean or volatility?

Cash is modeled as constant. No borrowing, changing cash yields, fees or inflation are included.

Theory
------
**Scale the premium above cash.** Cash earns a fixed rate here. Allocate a fraction of wealth
to the risky fund and the rest to cash. That same fraction scales both the extra return above
cash and the fund’s volatility.

For risky fraction y, \(\mu_c=r_f+y(\mu_T-r_f)\) and \(\sigma_c=y\sigma_T\). With a 2% cash rate and a 10% risky mean, the halfway mix earns an estimated 6%, not 5%. If no positive risky slope exists the model stays in cash.

**Desk check: translate exposure into a loss scenario.** Put 25% in the risky sleeve and 75% in cash. If the sleeve loses 12% in a stress interval and cash is flat over that interval, the account loses 3%. That is a loss conditional on the scenario, not a volatility forecast. Replacing cash with a bond ETF invalidates the cash calculation: the second sleeve now moves too.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download · Adj Close", "Mix a risky fund with cash", 3)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    fund = m.tangency(m.grid(m.returns(frame)))
    return pd.DataFrame(
        [
            {"Requested risky %": 100 * y, **m.cash_mix(fund, y)}
            for y in (0, 0.25, 0.5, 0.75, 1)
        ]
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
