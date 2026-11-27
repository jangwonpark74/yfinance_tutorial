"""Does a 55% probability behave like 55%?

When a logistic model says SPY is likely to rise next session, how often does that happen on later dates it never saw?

Label a strictly positive next return as one and a flat or negative return as zero. Fit logistic regression using training-only feature scales.
Group held-out probabilities into three fixed bands. Compare the group's average probability with the observed up frequency and count the days behind it.

Try narrower bands. If the apparent calibration improves but a band now has only two observations, how much evidence did you gain?

Reliability is not profitability or proof of discrimination. The exercise describes probabilities for an adjusted close-to-close return, not tradable odds.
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
    observed = test[ml.TARGET].gt(0)
    bands = pd.cut(
        prob,
        bins=[0, 0.45, 0.55, 1],
        labels=["0–45%", "45–55%", "55–100%"],
        include_lowest=True,
    )
    audit = pd.DataFrame(
        {"Band": bands, "Mean forecast %": 100 * prob, "Observed up %": 100 * observed}
    )
    means = audit.groupby("Band", observed=False)[
        ["Mean forecast %", "Observed up %"]
    ].mean()
    means["Days"] = audit.groupby("Band", observed=False).size()
    return means.reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
