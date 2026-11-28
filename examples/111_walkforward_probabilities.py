"""Audit a direction model across successive test windows

Does a logistic forecast beat the historical up frequency consistently, or does a single favorable stretch hide weak performance elsewhere?

Skip the first 252 eligible feature dates, then forecast in successive blocks of up to 63 sessions. At each boundary fit anew, using only labels ending strictly before the first test close.
Freeze both model and baseline inside each block. Score the squared distance from each probability to the actual zero-or-one outcome; lower Brier loss is better.

Export the fold scores. Pool squared errors using the Test N weights before calculating overall skill. Why is averaging the fold skill percentages not the same calculation?

This is a replay of historical forecasts on revised adjusted closes, not a live trial. Do not pick parameters by looking for the best fold. A probability score is not strategy P/L.

Theory
------
A Brier score prices confidence in a binary prediction: for probability 0.8 the squared error
is 0.04 on an up day and 0.64 on a non-up day. This distinguishes a confident mistake from a
near coin flip even when both predict the same sign. Each fold’s constant comparator uses
only its training up frequency. To assess the whole replay, pool the two sets of losses by
test-day count before taking their ratio; averaging fold skill percentages would give
different denominators equal influence.
"""

import pandas as pd

import lab
import ml_input as ml
import quant_input as q

CAPABILITY = (
    "yf.download + expanding-window evaluation",
    "Fold-by-fold probability skill and training cutoff CSV",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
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
                "Skill %": 100 * (1 - loss / reference)
                if reference > 0
                else float("nan"),
            }
        )
    if not rows:
        raise ValueError(
            "need more than 252 eligible feature dates for walk-forward scoring"
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
