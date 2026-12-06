r"""Backtest rolling historical VaR exceptions

How often did losses exceed a threshold actually available before the day began?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Estimate a 95th loss percentile from the preceding 126 observations. Count strict breaches and check whether they bunch on adjacent evaluated rows.

Run the script with `--case` to compare two 126-observation windows on the same fictional loss. Explain why the window that includes the scored loss is not prospective.

Adjacent-transition rates are descriptive, not a test of independence or loss severity. Missing calendar sessions cannot be inferred from the price panel.

Theory
------
Mark a breach only when today's loss is strictly greater than the loss threshold you set beforehand.
That threshold, value at risk (VaR), comes from the preceding 126 losses. If today's loss could
raise its own threshold, you'd be grading the forecast with the answer already in hand.

A nominal 5% breach rate is a long-run target, not a requirement that every window contain exactly
5%. A tiny miss and a catastrophic miss each count once. Frequency alone says nothing about the
dollars lost beyond the threshold.

The same number of breaches can be isolated or arrive in streaks: the sequences 0,0,1,1,0,0 and
0,1,0,1,0,0 both have two breaches, but only the first has a breach immediately after another
breach. Tabulate each next row by whether the prior row breached, using only pairs where both
forecasts exist. A missing denominator gives an unavailable rate, not 0%. A high rate on a handful
of pairs is weak evidence, not a formal independence result.

In the optional case, the prior 126 observations include seven 50% losses and 119 zero losses.
Linear interpolation places the historical 95% threshold at 37.5%. The next loss is exactly
50%, so it exceeds that threshold. Replacing the oldest zero with the scored loss gives eight
50% losses and a 50% threshold; the same loss now ties its own limit. Neither window shrank,
but only the first was available before the loss. The repeated losses are synthetic and chosen
to make the strict equality boundary visible, not to model a plausible daily return history.

**Worked case: same coverage, different breach size.** Run `--severity-case`. A synthetic
126-observation training tape sets a 1% threshold. Freeze it across two
20-session evaluation tapes to isolate severity. Both have one strict breach
on the same final session, so both report 5% exceptions. One breach is a 1.1%
loss, while the other is a 5% loss.

\[
b_t=\mathbf{1}\{L_t>v_t\},\qquad
e_t=\max(L_t-v_t,0).
\]

The excess over the threshold is 0.10 versus 4.00 percentage points, despite
identical exception frequency and timing. Excess measures how far the realized
loss exceeds the threshold, not how likely the breach was. It is not an
expected-shortfall forecast or a calibration test. Twenty sessions and one
breach do not establish calibration, and the frozen threshold here is only
for the synthetic comparison; the default replay still rolls its history.
"""

import sys

import lab
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + var exceptions",
    "Backtest rolling historical VaR exceptions",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def transitions(hit, valid):
    """Describe adjacent observed rows with two valid forecasts; never compress gaps."""
    pairs = valid & valid.shift(fill_value=False)
    prior_hit = hit.shift(fill_value=False)
    after_hit = pairs & prior_hit
    after_clean = pairs & ~prior_hit
    n_hit, n_clean = after_hit.sum(), after_clean.sum()
    hit_hit, clean_hit = (after_hit & hit).sum(), (after_clean & hit).sum()
    return {
        "Pairs after breach": n_hit,
        "Breaches after breach": hit_hit,
        "Breach after breach %": 100 * hit_hit / n_hit.where(n_hit > 0),
        "Pairs after nonbreach": n_clean,
        "Breaches after nonbreach": clean_hit,
        "Breach after nonbreach %": 100 * clean_hit / n_clean.where(n_clean > 0),
    }


def loss_threshold(loss):
    """Linear empirical 95th percentile of each complete, aligned 126-row window."""
    return loss.rolling(126, min_periods=126).quantile(0.95, interpolation="linear")


def explore(frame):
    loss = -q.returns(frame)
    threshold = loss_threshold(loss.shift())
    valid = threshold.notna()
    counts = valid.sum()
    hit = loss.gt(threshold) & valid
    hits = hit.sum()
    return q.by_asset(
        {
            "Forecasts": counts,
            "Exceptions": hits,
            "Observed %": 100 * hits / counts.where(counts > 0),
            "Nominal %": pd.Series(5.0, index=counts.index),
            **transitions(hit, valid),
        }
    )


def cutoff_case(scored_loss=0.5):
    """Hold the scored observation fixed and change only the history cutoff."""
    tape = pd.Series([0.0] * 119 + [0.5] * 7 + [scored_loss], index=range(1, 128))
    rows = []
    for label, aligned, first, end in (
        ("Prior only", tape.shift(), 1, 126),
        ("Includes scored loss", tape, 2, 127),
    ):
        threshold = loss_threshold(aligned).iloc[-1]
        rows.append(
            (
                label,
                first,
                end,
                end - first + 1,
                100 * threshold,
                100 * scored_loss,
                bool(scored_loss > threshold),
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Window",
            "First history row",
            "Last history row",
            "History observations",
            "Threshold %",
            "Scored loss %",
            "Strict breach",
        ],
    )


def severity_case():
    """Hold threshold, dates and breach count fixed; vary only the largest loss."""
    threshold = loss_threshold(pd.Series([0.01] * 126)).iloc[-1]
    losses = pd.DataFrame(
        {
            "Small breach": [0.0] * 19 + [0.011],
            "Large breach": [0.0] * 19 + [0.05],
        }
    )
    breach = losses.gt(threshold)
    worst = losses.max()
    return q.by_asset(
        {
            "Evaluated sessions": losses.count(),
            "Exceptions": breach.sum(),
            "Exception rate %": 100 * breach.mean(),
            "Frozen threshold %": 100 * threshold,
            "Worst loss %": 100 * worst,
            "Largest excess pp": 100 * (worst - threshold).clip(lower=0),
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(cutoff_case().to_string(index=False))
    elif sys.argv[1:] == ["--severity-case"]:
        print(
            "Original synthetic data: same exception count and timing, different losses."
        )
        print(severity_case().to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    else:
        lab.run(__file__, fetch, explore)
