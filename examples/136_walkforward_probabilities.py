"""Audit a direction model across successive test windows

Does a logistic forecast beat the historical up frequency consistently, or does a single favorable stretch hide weak performance elsewhere?

Skip the first 252 eligible feature dates, then forecast in successive blocks of up to 63 eligible dates. At each boundary fit anew, using only labels ending strictly before the first test close.
Freeze both model and baseline inside each block. Score the squared distance from each probability to the actual zero-or-one outcome; lower Brier loss is better.

Compare the Pooled row with a simple average of the fold skill percentages. Which
calculation gives one vote to each test observation rather than each fold?

This is a replay of historical forecasts on revised adjusted closes, not a live trial. Do not pick parameters by looking for the best fold. A probability score is not strategy P/L.

Theory
------
How much should a confident wrong call count against a forecaster? The Brier score compares the
quoted probability with one for an up day or zero otherwise and squares the difference. An 80%
forecast scores 0.04 if the market rises but 0.64 if it doesn't. Lower is better. Two forecasters
can pick the same direction and earn different scores.

Each test block has a simple rival: always quote the fraction of up days in the preceding training
sample. Add model errors across all test days, do the same for the rival, then compare the totals.
Averaging the blocks' skill percentages instead gives a short block too much influence when its
contribution to total baseline error is small.

Equivalently, each fold's relative skill is weighted by its baseline's total squared error when
those baseline errors are positive. For example, 63 dates with model/base losses 0.16/0.20 and one
date with losses 0.72/0.40 give +16.92% pooled skill, not the −30% unweighted average of the +20%
and −80% fold skills. The Pooled row spans the test sample but has no single training cutoff, size
or base rate. Skill is blank if the pooled baseline never makes a squared error.

Complete price rows are not proof that all scheduled dates are present. If
a price moves from 100 to 99 on the next session and then to 102, omitting
the 99 row changes a down label into an up label. For local research, pass
an independent exchange-session list as expected_sessions to explore; it
checks the dates before computing features or outcomes. Include the lookback,
test and final outcome dates, but not exchange closures. Without that list,
“next” means the next observed close, not a verified next exchange session.
"""

import lab
import ml_input as ml
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + expanding-window evaluation",
    "Fold-by-fold probability skill and training cutoff CSV",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame, *, expected_sessions=None):
    if expected_sessions is not None:
        lab.require_session_schedule(frame, expected_sessions)
    data = ml.dataset(frame)
    rows = []
    for start in range(252, len(data), 63):
        train, test = ml.split(data, start=start, size=63)
        prob = ml.up_probability(train, test)
        base = train[ml.TARGET].gt(0).mean()
        up = test[ml.TARGET].gt(0).astype(float)
        loss = (prob - up).pow(2).mean()
        reference = (base - up).pow(2).mean()
        rows.append(
            {
                "Fold": len(rows) + 1,
                "Train N": len(train),
                "Last training outcome": train["Outcome date"].iloc[-1],
                "First test close": test.index[0],
                "Last test close": test.index[-1],
                "Last outcome": test["Outcome date"].iloc[-1],
                "Test N": len(test),
                "Training up %": 100 * base,
                "Model Brier": loss,
                "Baseline Brier": reference,
                "Skill %": (
                    100 * (1 - loss / reference) if reference > 0 else float("nan")
                ),
            }
        )
    if not rows:
        raise ValueError(
            "need more than 252 eligible feature dates for walk-forward scoring"
        )
    folds = pd.DataFrame(rows)
    return pd.concat([folds, pd.DataFrame([pooled_score(folds)])], ignore_index=True)


def pooled_score(folds):
    """Pool held-out squared-error sums before calculating skill."""
    n = int(folds["Test N"].sum())
    loss = (folds["Model Brier"] * folds["Test N"]).sum() / n
    reference = (folds["Baseline Brier"] * folds["Test N"]).sum() / n
    return {
        "Fold": "Pooled",
        "First test close": folds["First test close"].iloc[0],
        "Last test close": folds["Last test close"].iloc[-1],
        "Last outcome": folds["Last outcome"].iloc[-1],
        "Test N": n,
        "Model Brier": loss,
        "Baseline Brier": reference,
        "Skill %": 100 * (1 - loss / reference) if reference > 0 else float("nan"),
    }


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
