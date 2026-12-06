r"""Separate win frequency from payoff size

Could Apple rise more often than it falls and still have a negative expected payoff?

Fit a logistic model for a positive session, then estimate the average up and non-up outcomes separately from training. Weight each payoff by its predicted probability before deducting costs.
Translate the score into a cash allocation after the signal close. Replay the next session using the published USD open and close.

Run --payoff-case. Keep the 75% up probability fixed, halve the average gain and explain why the same forecast no longer qualifies.

Conditional payoff sizes are held constant within each sign; large losses can be underestimated. A simulated fill is not a broker transaction.

Theory
------
Would you buy if the chance of a gain were 60%? Not if wins averaged only +20 basis points and the
other 40% of outcomes averaged −60. The weighted average is −12 basis points even before fees. This
model predicts the chance of a positive open-to-close return, then uses earlier average returns for
the up and non-up groups to translate chance into a payoff. A flat session belongs to the non-up
group. “Up” here means above zero, not above fees.

A missing return is not a flat day: reject an incomplete training tape before fitting rather than
counting it as non-up in the classifier and skipping it in the payoff average. Both sign groups must
have observed outcomes.

Let \(p\) be the probability of a strictly positive open-to-close return, \(g\) its
conditional mean in basis points, and \(m\) the conditional mean of non-up returns.
With \(g>0\), \(m\le 0\), and gross fee hurdle \(h\) in the same units, the score and
strict probability cutoff are
\[
E[R]=pg+(1-p)m,\qquad
E[R]>h\ \Longleftrightarrow\ p>\frac{h-m}{g-m}.
\]
If the cutoff is at least 100%, no probability passes. The 5 bp fee on each side
implies a gross hurdle of about 10.005 bp because the exit fee is on sale proceeds,
not on entry notional.

On the fictional tape, a 75% up forecast with a +40 bp average gain and a −60 bp
average non-up return implies +15 bp gross. The strict cutoff is about 70.005%.
Halving the average gain to +20 bp keeps the probability and the downside unchanged,
but reduces the score to 0 bp and raises the cutoff to about 87.506%. Only the first
case clears costs. These are decisions under stated synthetic assumptions, not
realized fills or evidence that the payoff averages are stable.
"""

import sys

import lab
import numpy as np
import pandas as pd
import trade_replay as tr
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

CAPABILITY = ("yf.download + Payoff asymmetry", "AAPL dated trade ledger", 3)
TERMS = {
    "Payoff asymmetry": "The difference between the typical size of a winning and losing outcome.",
    "Opening limit": "A maximum entry price fixed before the next open. In this replay an opening price above it means no trade that day.",
}
SCORE = "Expected gross bp"


def fetch():
    return tr.bars("AAPL")


def expected_gross_bp(up_probability, up_mean_bp, nonup_mean_bp):
    return up_probability * up_mean_bp + (1 - up_probability) * nonup_mean_bp


def decide(train, features):
    outcomes = train[tr.Y]
    if not np.isfinite(outcomes.to_numpy(dtype=float, na_value=np.nan)).all():
        raise ValueError(
            "payoff fit needs finite training returns before sign labeling"
        )
    up = outcomes.gt(0)
    if up.nunique() != 2:
        raise ValueError("payoff fit needs both up and non-up training outcomes")
    model = make_pipeline(StandardScaler(), LogisticRegression()).fit(train[tr.X], up)
    p = model.predict_proba(features)[:, 1]
    bp = expected_gross_bp(p, outcomes.loc[up].mean(), outcomes.loc[~up].mean())
    return bp, bp > tr.HURDLE


def explore(frame):
    return tr.replay(frame, decide, SCORE)


def payoff_case():
    """Change one payoff size at fixed probability, non-up mean and fees."""
    p, nonup_mean = 0.75, -60
    rows = []
    for name, up_mean in (("Original gain", 40), ("Half gain", 20)):
        gross = expected_gross_bp(p, up_mean, nonup_mean)
        cutoff = (tr.HURDLE - nonup_mean) / (up_mean - nonup_mean)
        rows.append(
            (name, 100 * p, up_mean, nonup_mean, 100 * cutoff, gross, gross > tr.HURDLE)
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Case",
            "Up probability %",
            "Mean up bp",
            "Mean non-up bp",
            "Break-even probability %",
            "Expected gross bp",
            "Order",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--payoff-case"]:
        print(
            f"Original synthetic teaching data | strict gross hurdle {tr.HURDLE:.3f} bp"
        )
        print(payoff_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
