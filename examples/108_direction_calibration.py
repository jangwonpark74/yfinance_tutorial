"""Does a 55% probability behave like 55%?

When a logistic model says SPY is likely to rise next session, how often does that happen on later dates it never saw?

Label a strictly positive next return as one and a flat or negative return as zero. Fit logistic regression using training-only feature scales.
Group held-out probabilities into three fixed bands. Compare mean forecast with observed frequency,
then measure squared probability error on the same individual outcomes.

Swap the outcomes paired with the 46% and 54% forecasts in the worked example. Which
band statistics stay fixed, and which one sees that the predictions got worse?

Reliability is not profitability or proof of discrimination. The exercise describes probabilities for an adjusted close-to-close return, not tradable odds.

Theory
------
Calibration asks whether events assigned a probability p occur about p of the time. Ten
forecasts near 60% with six subsequent up days could be well calibrated as a group, even
though four individual calls would be wrong if treated as certain. A model that always
predicts the unconditional up rate could also be calibrated while distinguishing no dates at
all. Compare observed frequency with the mean forecast actually inside the bin, not the bin
midpoint or the fraction of trades that made money after fees.

The calibration gap is mean forecast minus observed frequency, in percentage points.
It can be zero even when the pairing between forecasts and outcomes matters. Two forecasts,
46% and 54%, with one up outcome have a zero gap in the middle band. If the 54% forecast
precedes the up outcome, mean squared probability error (Brier loss) is 0.2116; if it
precedes the non-up outcome, the loss is 0.2916. The average gap cannot tell them apart.
Each band's contribution to overall holdout Brier loss is its share of dates times its
mean loss. Sum contributions, not band means. An empty band has no estimated loss and
contributes zero to the overall sum.
"""

import pandas as pd

import lab
import ml_input as ml
import quant_input as q

CAPABILITY = (
    "yf.download + logistic regression",
    "Holdout probability reliability table",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    train, test = ml.split(ml.dataset(frame))
    prob = ml.up_probability(train, test)
    return reliability(prob, test[ml.TARGET].gt(0))


def reliability(prob, observed):
    """Audit fixed bins using one finite forecast and one binary outcome per date."""
    if (prob.empty or not prob.index.is_unique or not prob.index.equals(observed.index)
            or not prob.between(0, 1).fillna(False).all() or not observed.isin([0, 1]).all()):
        raise ValueError("need matching dated probabilities in [0, 1] and binary outcomes")
    observed = observed.astype(float)
    bands = pd.cut(
        prob,
        bins=[0, 0.45, 0.55, 1],
        labels=["0–45%", "45–55%", "55–100%"],
        include_lowest=True,
    )
    audit = pd.DataFrame(
        {"Band": bands, "Mean forecast %": 100 * prob, "Observed up %": 100 * observed,
         "Mean Brier loss": (prob - observed).pow(2)}
    )
    groups = audit.groupby("Band", observed=False)
    means = groups.mean()
    means["Days"] = groups.size()
    means["Forecast less observed pp"] = means["Mean forecast %"] - means["Observed up %"]
    means["Overall Brier contribution"] = (
        means["Mean Brier loss"].fillna(0) * means["Days"] / len(audit)
    )
    return means.reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
