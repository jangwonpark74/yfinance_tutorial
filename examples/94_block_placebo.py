"""Compare active timing returns with a block sign placebo

Could the sign of the measured active mean be fragile across market blocks?

Read the saved adjusted closes for SPY in date order.
Form active returns versus half exposure, then randomly flip signs of whole block sums under an explicit null.

Repeat with longer blocks. Why does the effective amount of evidence shrink?

The null is conditional and approximate. Selecting the rule after viewing the result invalidates the nominal interpretation.

Theory
------
Centering exposure at 0.5 makes an invested day and a cash day opposite deviations from a
half-invested reference. Multiplying that deviation by the market return gives a signed
timing advantage. Flipping the sign of a whole ten-day sum preserves the magnitudes and
within-block pattern, but exchanges advantage and disadvantage under a symmetry assumption.
The two-sided p-value counts equally or more extreme magnitudes; it is not the probability
the strategy will lose money.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + block placebo",
    "Compare active timing returns with a block sign placebo",
    3,
)


def fetch():
    return q.adjusted("SPY")


def explore(frame):
    p = q.prices(frame)["SPY"]
    r = p.pct_change(fill_method=None)
    ma = p.rolling(50).mean()
    held = p.gt(ma).where(ma.notna()).astype(float).shift(2)
    a = ((held - 0.5) * r).dropna()
    k = 10
    a = a.iloc[: len(a) // k * k]
    if len(a) < 2 * k:
        raise ValueError("need at least two complete post-warmup placebo blocks")
    sums = a.groupby(np.arange(len(a)) // k).sum().to_numpy()
    rng = np.random.default_rng(94)
    null = 1e4 * (rng.choice([-1, 1], size=(2000, len(sums))) @ sums) / len(a)
    observed = 1e4 * a.mean()
    pval = (1 + np.count_nonzero(np.abs(null) >= abs(observed))) / (1 + len(null))
    return pd.DataFrame(
        {
            "Statistic": ["Placebo 2.5%", "Observed", "Placebo 97.5%"],
            "Mean bp": [np.quantile(null, 0.025), observed, np.quantile(null, 0.975)],
            "Two-sided p": pval,
            "Blocks": len(sums),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
