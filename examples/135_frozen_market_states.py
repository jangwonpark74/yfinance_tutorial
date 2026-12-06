r"""Discover market states without future-return labels

Can stock volatility and bond momentum separate SPY sessions into two recognizable groups without using tomorrow’s outcome?

Fit two k-means centers on earlier standardized stock-volatility and bond-momentum features. Name the centers by training volatility, or by bond momentum if their stock-volatility centers tie.
Freeze the scaler, centers and each center’s largest training-member distance.
Assign later sessions to their nearest center and flag those beyond that reference distance.

Try adding a test feature vector much farther from both centers. Does it still receive a
state, and which fields show that the assignment is far from its training members? Run the
optional --mixture-case for the analogous check with Gaussian state probabilities.

A cluster is a geometric grouping, not an observed economic regime. A state named higher-vol need not have a larger next move in the holdout.

Theory
------
Imagine sorting past days on a map with two axes: stock volatility and bond momentum. Put both on
comparable scales using earlier data. K-means finds two centers and groups days by closeness to
them. The numbers assigned to the groups are arbitrary, so name them by the centers' training
volatility. If that is effectively tied, use bond momentum rather than calling identical volatility
values “high” and “low.”

Every later day gets the name of its nearer frozen center, even a day that looks like nothing in
training. Suppose the centers sit at −1 and +1 and the members near +1 were at most 0.4 units away.
A new point at +6 is assigned to +1, but at five units away it falls outside that group's past
range. The lab flags this weak match; it doesn't declare a new state or attach a confidence level.
The later return is used to summarize outcomes, never to assign the day.

The optional synthetic Gaussian mixture illustrates the analogous distinction for
probabilistic assignments. Give two components equal prior weights, means of −1 and +1,
and unit variance. The probability of the right component conditional on the observation
rises from 88.08% at \(x=1\) to almost 100% at \(x=8\), but the mixture log-density falls from
−1.485 to −26.112. The assignment is more decisive even though both components explain
the latter observation poorly. In scikit-learn, predict_proba gives the conditional
component probabilities and score_samples gives the mixture log-density. In a rolling
model, compare the score to earlier calibration observations scored with that same fit
and feature transform. Density depends on units and dimension; a low score is a model-fit
diagnostic, not proof of a new market regime or a validated trading cutoff.
"""

import sys

import lab
import ml_input as ml
import numpy as np
import pandas as pd
import quant_input as q
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

CAPABILITY = (
    "yf.download + KMeans",
    "Frozen market states and subsequent move sizes",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def explore(frame):
    train, test = ml.split(ml.dataset(frame))
    columns = ["SPY 20d vol %", "TLT 5d %"]
    if len(train[columns].drop_duplicates()) < 2:
        raise ValueError("need two distinct training feature vectors")
    scaler = StandardScaler().fit(train[columns])
    earlier = scaler.transform(train[columns])
    later_features = scaler.transform(test[columns])
    model = KMeans(n_clusters=2, n_init=10, random_state=7).fit(earlier)
    centers = scaler.inverse_transform(model.cluster_centers_)
    assigned = model.predict(later_features)
    train_distance = np.linalg.norm(
        earlier - model.cluster_centers_[model.labels_], axis=1
    )
    test_distance = np.linalg.norm(
        later_features - model.cluster_centers_[assigned], axis=1
    )
    if np.isclose(centers[0, 0], centers[1, 0], rtol=1e-12, atol=1e-12):
        names = ["Lower bond-momentum center", "Higher bond-momentum center"]
        order = np.argsort(centers[:, 1])
    else:
        names = ["Lower-vol center", "Higher-vol center"]
        order = np.argsort(centers[:, 0])
    rows = []
    for name, k in zip(names, order):
        members = assigned == k
        later = test.loc[members]
        radius = train_distance[model.labels_ == k].max()
        rows.append(
            {
                "State": name,
                "Center daily vol %": centers[k, 0],
                "Center TLT 5d %": centers[k, 1],
                "Train N": (model.labels_ == k).sum(),
                "Test N": len(later),
                "Max training distance": radius,
                "Beyond training distance N": int(
                    (test_distance[members] > radius).sum()
                ),
                "Next absolute move %": later[ml.TARGET].abs().mean(),
            }
        )
    return pd.DataFrame(rows)


def mixture_case():
    """Score three invented observations under two fixed unit Gaussians."""
    x = np.array([0.0, 1.0, 8.0])
    means = np.array([-1.0, 1.0])
    weighted_log_densities = (
        -np.log(2) - 0.5 * np.log(2 * np.pi) - 0.5 * (x[:, None] - means) ** 2
    )
    mixture_log_density = np.logaddexp.reduce(weighted_log_densities, axis=1)
    right = np.exp(weighted_log_densities[:, 1] - mixture_log_density)
    return pd.DataFrame(
        {
            "Observation x": x,
            "Right component %": 100 * right,
            "Mixture log-density": mixture_log_density,
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--mixture-case"]:
        print(mixture_case().round(8).to_string(index=False))
    else:
        lab.run(__file__, fetch, explore)
