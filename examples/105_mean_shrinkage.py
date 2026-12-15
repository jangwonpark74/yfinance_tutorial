r"""Shrink noisy means before choosing weights

What happens when we trust the differences between asset means less?

Blend each sample mean toward the cross-asset average by 0%, 50% or 100%. Keep the covariance matrix and aversion four fixed, then rescore every feasible mix.

At full shrinkage compare the selected risk with the three-asset minimum in Lab 95. Must the weight vectors be unique?

The shrinkage strengths are examples, not fitted hyperparameters. A quieter allocation is not proof of a better forecast.

Theory
------
**Move each forecast toward a common estimate.** Take the arithmetic average of the three
sample means. Blend each fund’s mean with that common value. Increasing the weight on the
common estimate narrows the gaps that drive the optimizer’s choices.

Use \(\tilde\mu_i=(1-s)\hat\mu_i+s\bar\mu\). At full shrinkage every fully invested mix has the same expected return. Maximizing mean minus a positive variance penalty then reduces to minimizing variance; it does not reduce to assigning equal capital.

**Desk check: what exactly was shrunk?** With fully invested weights and a common target, the target adds the same constant to every portfolio's score. At 50% shrinkage and aversion four, the winning weights should match an unshrunk optimum at aversion eight: divide the objective by the fraction of the original mean signal that remains. That equivalence concerns the ranking, not the reported means; it need not hold for asset-specific targets.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Shrink noisy means before choosing weights",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    r = m.returns(frame)
    rows = []
    for strength in (0, 0.5, 1):
        best = m.preference(m.grid(r, shrink=strength), 4)
        rows.append({"Shrinkage %": 100 * strength, **m.report(best)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
