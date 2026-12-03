"""Compare active timing returns with a block sign placebo

Could the sign of the measured active mean be fragile across market blocks?

Read the saved adjusted closes for SPY in date order.
Form active returns versus half exposure, then randomly flip signs of whole block sums under an explicit null.

With two positive block totals, list the four possible sign assignments. Which tie the observed magnitude? Then try longer blocks.

The null is conditional and approximate. Selecting the rule after viewing the result invalidates the nominal interpretation.

Theory
------
Did moving between cash and the market help relative to always keeping half the account invested?
Subtract 0.5 from the invested fraction, then multiply by the market return. Being fully invested on
an up day helps relative to half exposure; being in cash on the same day hurts.

Add those differences within ten-day blocks. The placebo test asks what totals we'd see if each
block's advantage could just as plausibly have had the opposite sign. Flipping a whole block keeps
the size and internal pattern of its moves together. The two-sided p-value counts results at least
as extreme in either direction under that symmetry assumption. It is not the chance of a future
trading loss.

For two positive block totals of 4% and 6%, the four signed totals are
+10%, +2%, −2% and −10%. Two of the four are just as extreme as the
observed +10%, so the exact two-sided probability is 50% under independent,
equally likely block signs. The script samples sign assignments instead of
enumerating them and adds one to both the exceedance count and draw count.
Compute the observed and simulated totals from the same block sums, before
converting to mean basis points. Otherwise roundoff from two different
summation paths can make even the all-positive assignment appear smaller
than the observed statistic and omit it from the count.
"""

from math import fsum

import lab
import numpy as np
import pandas as pd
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
    signs = rng.choice([-1, 1], size=(2000, len(sums)))
    simulated = np.array([fsum(sign * sums) for sign in signs])
    observed_total = fsum(sums)
    extreme = np.count_nonzero(np.abs(simulated) >= abs(observed_total))
    pval = (1 + extreme) / (1 + len(simulated))
    null = 1e4 * simulated / len(a)
    observed = 1e4 * observed_total / len(a)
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
