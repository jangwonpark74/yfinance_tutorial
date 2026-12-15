r"""Hold volatility fixed and change correlation

What would disappear if all three funds moved in lockstep?

Price the risk of one 50/30/20 mix in three worlds: observed covariances, zero correlation and perfect positive correlation. Keep each marginal volatility fixed.

Set all three return paths equal. Which correlation scenario reproduces the risk of a single fund?

Zero and perfect correlations are scenarios. Neither is a forecast inferred from the latest close.

Theory
------
**Hold individual volatilities fixed.** Split the account equally between two equally volatile
funds. With perfect positive correlation, their swings reinforce each other and volatility
stays unchanged. With zero correlation, each contributes one quarter of its variance, halving
total variance.

Write \(\Sigma=D\rho D\), where D contains the individual volatilities. Replacing only the correlation matrix leaves its diagonal variances unchanged. Under perfect positive correlation, portfolio volatility equals the weighted average of the individual volatilities.

**Desk check: is lockstep a worst case?** For a long-only book with fixed individual volatilities, yes for variance, not for loss. Two equally weighted sleeves at 10% volatility give 7.071% together at zero correlation and 10% at perfect positive correlation. Neither number caps a drawdown. If the stress is an inflation shock, test higher stock and bond volatilities separately rather than attributing the whole change to correlation.
"""

import lab
import modern_portfolio as m
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Hold volatility fixed and change correlation",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    cov = m.returns(frame).cov().to_numpy() * m.YEAR
    sd = np.sqrt(np.diag(cov))
    worlds = {
        "Observed": cov,
        "Uncorrelated": np.diag(sd**2),
        "Perfect positive": np.outer(sd, sd),
    }
    return pd.DataFrame(
        [
            {
                "Correlation": name,
                "Vol %": 100 * np.sqrt(max(0, m.POLICY @ s @ m.POLICY)),
            }
            for name, s in worlds.items()
        ]
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
