r"""Compare benchmark sensitivity on up and down days

Does QQQ have the same fitted market sensitivity on both sides of zero?

Read the saved adjusted closes for SPY, QQQ in date order.
Estimate each slope on its own SPY-sign subsample. Keep flat days visible and distinguish a slope from a ratio of mean returns.

Subtract 1 percentage point from every QQQ return on SPY down days. Which metric changes: the slope, the ratio of means, or both?

This is conditional descriptive exposure, not a hedge you could select using tomorrow’s return sign.

Theory
------
Does the asset respond differently on days the market falls? Keep only the dates when SPY fell and
fit a line to the two returns on those dates. Downside beta is its slope: how much the asset return
tends to change for a change in the benchmark return within that group. Use the group's own
benchmark variance, not the variance across all days. A handful of down days with almost identical
SPY returns provides little evidence about that slope.

Beta is not the ratio of mean returns. For example, if QQQ consistently earns two times the SPY
return minus one percentage point in the down subset, beta is 2 but the ratio of means exceeds 2 on
that subset. A flat SPY day is neither up nor down, but it is still an observation in the all-days
fit. The classroom audit withholds beta for fewer than three pairs or zero benchmark variance.

The optional synthetic case has slope +1 on both market-down and
market-up dates. Both fits include an intercept. Nevertheless, the pooled
slope is −2: the asset averages +5% when the market averages −2%,
and −5% when the market averages +2%. The covariance decomposition,
using the population convention for this identity, shows why:
\[
\operatorname{Cov}(X,Y)=
\mathbb{E}[\operatorname{Cov}(X,Y\mid G)]+
\operatorname{Cov}(\mathbb{E}[X\mid G],\mathbb{E}[Y\mid G]).
\]
Here \(G\) is the observed market sign. The within-group term is positive,
but the between-group term is negative and larger in magnitude. The two
conditional slopes answer how the asset varies with market moves within
each subset, not whether the asset paid off on the average down date.
This is an illustration of pooling, not evidence of a tradeable hedge or
a market sign that was knowable in advance.

Run `uv run --offline --no-sync python examples/69_downside_beta.py --pooling-case`
to compare the same paired returns under the conditional and pooled fits.

"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + downside beta",
    "Compare benchmark sensitivity on up and down days",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ")


def summarize(r):
    rows = []
    subsets = [
        ("Down", r.SPY < 0),
        ("Up", r.SPY > 0),
        ("Flat", r.SPY == 0),
        ("All", r.SPY.notna()),
    ]
    for name, mask in subsets:
        d = r.loc[mask]
        v = d.SPY.var() if len(d) >= 2 else np.nan
        varied = d.SPY.nunique() > 1
        beta = d.QQQ.cov(d.SPY) / v if len(d) >= 3 and varied and v > 0 else np.nan
        market_mean = d.SPY.mean()
        asset_mean = d.QQQ.mean()
        rows.append(
            {
                "Subset": name,
                "Pairs": len(d),
                "Beta": beta,
                "SPY daily SD %": 100 * np.sqrt(v),
                "SPY mean %": 100 * market_mean,
                "QQQ mean %": 100 * asset_mean,
                "Mean return ratio": (
                    asset_mean / market_mean
                    if name in {"Down", "Up"} and len(d)
                    else np.nan
                ),
            }
        )
    return pd.DataFrame(rows)


def explore(frame):
    return summarize(q.returns(frame))


def pooling_case():
    """Use the usual lab slopes on a fictional tape with different group means."""
    tape = pd.DataFrame(
        {
            "SPY": [-0.03, -0.02, -0.01, 0.01, 0.02, 0.03],
            "QQQ": [0.04, 0.05, 0.06, -0.06, -0.05, -0.04],
        }
    )
    return tape.mul(100).add_suffix(" synthetic return %"), summarize(tape)


if __name__ == "__main__":
    if sys.argv[1:] == ["--pooling-case"]:
        print(
            "Original synthetic data: six paired sessions, not observed SPY or QQQ returns."
        )
        tape, fits = pooling_case()
        print(tape.to_string(index=False, float_format="{:.2f}".format))
        print()
        print(
            fits.to_string(index=False, na_rep="Withheld", float_format="{:.4f}".format)
        )
    else:
        lab.run(__file__, fetch, explore)
