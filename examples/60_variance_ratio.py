r"""Test variance scaling across disjoint blocks

Does multi-day log-return variance scale in proportion to the horizon?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare variance of complete five-day sums to five times the daily variance on exactly those days.

Compare the two anchors. Then run the optional --sharpe-case to see whether ignoring serial dependence can reverse two strategies' rankings.

This is a descriptive non-overlapping variance ratio, not a heteroskedasticity-robust hypothesis test.

Theory
------
A week's return depends on whether daily moves reinforce or offset each other. Five daily log
returns add exactly. If each has the same variance and the days are uncorrelated, the variance of
their sum is five times daily variance. The variance ratio compares the measured five-session
variance with that benchmark. Moves that persist tend to raise it; moves that reverse tend to lower
it, because cross-day relationships also enter the variance of the sum.

Using nonoverlapping weeks avoids counting the same day twice, but leaves fewer weeks to measure. A
ratio different from one is an observation, not a test proving that returns are predictable.

The second anchor skips the first daily log return, then forms its own complete
blocks. Recalculate the daily variance using exactly the returns in those blocks,
not the full history or the baseline anchor’s dates. Report both predetermined
anchors: they share data and are sensitivity checks, not independent tests. A
ratio is undefined with fewer than two complete blocks or zero daily variance.
An identical nonzero return each day still has zero variance. Withhold the
ratio rather than dividing by a tiny rounding error.

The optional reporting case uses a separate population model of monthly excess returns.
Two strategies each take values of −1% and +3%, with equal stationary
odds. Both have a 1% mean, 2% standard deviation, and monthly Sharpe of 0.50. For independent
months the standard deviation of the 12-month sum is 6.93%. With a 75% chance of remaining
in the same state, correlation at lag k is \(0.5^k\), and the standard deviation of
the sum rises to 11.31%. Aggregate variance is monthly variance times
\(12+2\sum_{k=1}^{11}(12-k)\rho_k\).
The conventional square-root-of-12 scaling assigns both a Sharpe of 1.73, although the
persistent strategy's 12-month ratio is only 1.06. An independent strategy with monthly
Sharpe of 0.40 scores 1.39 over 12 months, reversing the shortcut's ranking.
This is the mean divided by the standard deviation of the sum, not a compounded return
or a sample estimate of any real strategy. See Andrew W. Lo, The Statistics of Sharpe
Ratios (2002), DOI 10.2469/faj.v58.n4.2453, for the stationary-return horizon conversion.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + variance ratio",
    "Test variance scaling across disjoint blocks",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def variance_ratio(log_returns, offset, horizon=5):
    available = log_returns.iloc[offset:]
    days = available.iloc[: len(available) // horizon * horizon]
    blocks = days.groupby(np.arange(len(days)) // horizon).sum()
    daily_variance = days.var(ddof=1)
    # With fewer than two blocks pandas leaves sample variance undefined.
    varying = days.nunique().gt(1)
    denominator = horizon * daily_variance.where(varying & daily_variance.gt(0))
    ratio = blocks.var(ddof=1) / denominator
    return ratio, len(blocks)


def explore(frame):
    r = np.log1p(q.returns(frame))
    base, base_blocks = variance_ratio(r, offset=0)
    shifted, shifted_blocks = variance_ratio(r, offset=1)
    return q.by_asset(
        {
            "Variance ratio": base,
            "Complete blocks": base_blocks,
            "Shifted variance ratio": shifted,
            "Shifted complete blocks": shifted_blocks,
        }
    )


def sharpe_case():
    """Calculate population moments from known synthetic lag correlations."""
    months = 12
    monthly_sd_pct = 2.0
    rows = []
    for name, mean, stay in (
        ("Independent", 1.0, 0.5),
        ("Persistent", 1.0, 0.75),
        ("Lower monthly ratio, independent", 0.8, 0.5),
    ):
        lag_one = 2 * stay - 1
        multiplier = months + 2 * sum(
            (months - k) * lag_one**k for k in range(1, months)
        )
        horizon_sd = monthly_sd_pct * np.sqrt(multiplier)
        monthly_ratio = mean / monthly_sd_pct
        rows.append(
            (
                name,
                mean,
                monthly_sd_pct,
                monthly_ratio,
                lag_one,
                multiplier,
                months * mean,
                horizon_sd,
                monthly_ratio * np.sqrt(months),
                months * mean / horizon_sd,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Monthly excess mean %",
            "Monthly SD %",
            "Monthly Sharpe",
            "Lag-one correlation",
            "Variance multiplier",
            "12-month sum mean %",
            "12-month sum SD %",
            "Square-root-of-12 shortcut",
            "12-month sum ratio",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--sharpe-case"]:
        print(sharpe_case().to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    else:
        lab.run(__file__, fetch, explore)
