"""Backtest rolling historical VaR exceptions

How often did losses exceed a threshold actually available before the day began?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Estimate a 95th loss percentile from the preceding 126 observations. Count strict breaches and check whether they bunch on adjacent evaluated rows.

Run the script with `--case` to compare two 126-observation windows on the same fictional loss. Explain why the window that includes the scored loss is not prospective.

Adjacent-transition rates are descriptive, not a test of independence or loss severity. Missing calendar sessions cannot be inferred from the price panel.

Theory
------
An exception compares today’s loss with yesterday’s estimate of a high loss quantile. The
rolling 126-loss history must exclude today: otherwise a severe loss could raise the very
limit against which it is judged. Equality does not count as a breach here. The nominal 5% is
a long-run calibration target, not a quota for every window. One very severe breach and one
marginal breach count equally, so frequency alone cannot validate a reserve for tail
severity. The same number of breaches can be isolated or arrive in streaks: the
sequences 0,0,1,1,0,0 and 0,1,0,1,0,0 both have two breaches, but only the
first has a breach immediately after another breach. Tabulate each next row by
whether the prior row breached, using only pairs where both forecasts exist.
A missing denominator gives an unavailable rate, not 0%. A high rate on a
handful of pairs is weak evidence, not a formal independence result.

In the optional case, the prior 126 observations include seven 50% losses and 119 zero losses.
Linear interpolation places the historical 95% threshold at 37.5%. The next loss is exactly
50%, so it exceeds that threshold. Replacing the oldest zero with the scored loss gives eight
50% losses and a 50% threshold; the same loss now ties its own limit. Neither window shrank,
but only the first was available before the loss. The repeated losses are synthetic and chosen
to make the strict equality boundary visible, not to model a plausible daily return history.
"""

import sys

import pandas as pd
import lab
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
        rows.append((label, first, end, end - first + 1, 100 * threshold,
                     100 * scored_loss, bool(scored_loss > threshold)))
    return pd.DataFrame(rows, columns=[
        "Window", "First history row", "Last history row", "History observations",
        "Threshold %", "Scored loss %", "Strict breach",
    ])


if __name__ == "__main__":
    if sys.argv[1:] == ["--case"]:
        print(cutoff_case().to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
