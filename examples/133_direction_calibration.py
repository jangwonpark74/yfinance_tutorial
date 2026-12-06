r"""Does a 55% probability behave like 55%?

When a logistic model says SPY is likely to rise next session, how often does that happen on later dates it never saw?

Label a strictly positive next return as one and a flat or negative return as zero. Fit logistic regression using training-only feature scales.
Group held-out probabilities into three fixed bands. Compare mean forecast with observed frequency,
then measure squared probability error on the same individual outcomes.

Swap the outcomes paired with the 46% and 54% forecasts in the worked example. Which
band statistics stay fixed, and which one sees that the predictions got worse? Run --resolution-case to compare two equally calibrated forecasts on the same outcomes.

Reliability is not profitability or proof of discrimination. The exercise describes probabilities for an adjusted close-to-close return, not tradable odds.

Theory
------
If a forecaster repeatedly says “about a 60% chance of an up day,” do roughly six in ten of those
days finish up? That's calibration: judge a group of similar probabilities against how often the
event happened, not whether one prediction came true. Compare the observed fraction with the actual
average forecast in that group, not the midpoint of its label.

A model that repeats the market's long-run up frequency could be well calibrated yet never
distinguish one day from another. And an up day here means a strictly positive return, not
necessarily a profit after fees.

The calibration gap is mean forecast minus observed frequency, in percentage points.
It can be zero even when the pairing between forecasts and outcomes matters. Two forecasts,
46% and 54%, with one up outcome have a zero gap in the middle band. If the 54% forecast
precedes the up outcome, mean squared probability error (Brier loss) is 0.2116; if it
precedes the non-up outcome, the loss is 0.2916. The average gap cannot tell them apart.
Each band's contribution to overall holdout Brier loss is its share of dates times its
mean loss. Sum contributions, not band means. An empty band has no estimated loss and
contributes zero to the overall sum. The first band includes 0% and 45%;
the middle includes 55% but not 45%; the last includes 100% but not 55%.

In the separate synthetic resolution case, both methods are scored on the same eight
outcomes. A constant 50% forecast matches the overall up frequency but cannot
distinguish any dates. A second set assigns 25% to four dates with one up and
75% to four dates with three ups. Every occupied band is still perfectly
calibrated in the example. Yet Brier loss is 0.2500 for the constant forecast
and 0.1875 for the separated forecast. The improvement of 0.0625 equals the
weighted spread of the two observed group frequencies around 0.50:
\(\tfrac12(0.25-0.50)^2+\tfrac12(0.75-0.50)^2\). This is resolution on an
invented tape, not evidence that zero bin gaps imply a model will generalize.
"""

import sys

import lab
import ml_input as ml
import pandas as pd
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
    if (
        prob.empty
        or prob.index.nlevels != 1
        or prob.index.hasnans
        or not prob.index.is_unique
        or not prob.index.equals(observed.index)
        or not prob.between(0, 1).fillna(False).all()
        or not observed.isin([0, 1]).all()
    ):
        raise ValueError(
            "need matching dated probabilities in [0, 1] and binary outcomes"
        )
    observed = observed.astype(float)
    bands = pd.cut(
        prob,
        bins=[0, 0.45, 0.55, 1],
        labels=["0–45%", "45–55%", "55–100%"],
        include_lowest=True,
    )
    audit = pd.DataFrame(
        {
            "Band": bands,
            "Mean forecast %": 100 * prob,
            "Observed up %": 100 * observed,
            "Mean Brier loss": (prob - observed).pow(2),
        }
    )
    groups = audit.groupby("Band", observed=False)
    means = groups.mean()
    means["Days"] = groups.size()
    means["Forecast less observed pp"] = (
        means["Mean forecast %"] - means["Observed up %"]
    )
    means["Overall Brier contribution"] = (
        means["Mean Brier loss"].fillna(0) * means["Days"] / len(audit)
    )
    return means.reset_index()


def resolution_case():
    """Compare two fully specified forecast sets on one fictional binary tape."""
    outcomes = pd.Series([0, 0, 0, 1, 1, 1, 1, 0])
    rate = outcomes.mean()
    rows = []
    for name, values in (
        ("Constant 50%", [0.50] * 8),
        ("Separated 25% / 75%", [0.25] * 4 + [0.75] * 4),
    ):
        forecasts = pd.Series(values, index=outcomes.index)
        table = reliability(forecasts, outcomes)
        occupied = table.loc[table.Days.gt(0)]
        separation = (
            (occupied["Observed up %"] / 100 - rate).pow(2) * occupied.Days
        ).sum() / len(outcomes)
        rows.append(
            (
                name,
                len(occupied),
                occupied["Forecast less observed pp"].abs().max(),
                table["Overall Brier contribution"].sum(),
                separation,
            )
        )
    return pd.DataFrame(
        rows,
        columns=[
            "Forecast",
            "Occupied bands",
            "Largest calibration gap pp",
            "Brier loss",
            "Grouped resolution",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--resolution-case"]:
        print("Original synthetic teaching data | same eight realized outcomes")
        print(resolution_case().to_string(index=False, float_format="{:.4f}".format))
    else:
        lab.run(__file__, fetch, explore)
