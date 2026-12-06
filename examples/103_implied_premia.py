r"""Infer the premia that would justify a policy

Instead of asking for weights given expected returns, what returns make an existing portfolio look optimal?

Treat 50/30/20 as an assumed reference portfolio. Multiply its covariance exposure by risk aversion four to infer annual excess-return inputs, then compare with historical mean less assumed cash.

Double risk aversion without changing the policy. Which return column doubles, and which stays fixed?

These are reverse-optimized premia under a model, not observed equilibrium returns. The policy weights are assumed, not market capitalizations.

Theory
------
An optimizer usually starts with returns and produces weights. Reverse optimization asks what rewards would compensate investors for the incremental risk of the weights they already hold. A volatile asset can have a small implied premium if it moves against the policy.

With cash as the funding asset the first-order condition gives \(\pi=A\Sigma w\). The units are annual decimal excess return. These numbers are one coherent prior for the reference policy; an investor can disagree about the policy or the risk aversion.

**Desk check: reconcile the policy premium.** Weight the implied premia by the policy weights. They must sum to \(w^\top\pi=A\sigma_p^2\). At aversion four, a policy with 10% annual volatility therefore implies a 4% portfolio premium. A committee can reject that assumption, but comparing the implied numbers with a short historical mean cannot by itself identify a mispriced ETF. Binding caps would add constraint terms to the first-order condition.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Infer the premia that would justify a policy",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    r = m.returns(frame)
    implied = 4 * m.YEAR * r.cov() @ m.POLICY
    return q.by_asset(
        {
            "Policy %": pd.Series(100 * m.POLICY, index=r.columns),
            "Implied premium %": 100 * implied,
            "Historical premium %": 100 * (m.YEAR * r.mean() - m.CASH),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
