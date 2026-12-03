r"""Separate historical VaR from expected shortfall

Where does the loss tail begin, and how severe were the days beyond it?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare the average at or above the interpolated 95th percentile with an expected shortfall that uses exactly the worst 5% of empirical probability mass.

In the student SPY example, why does the inclusive mean use three whole observations when exactly 5% of 30 is only 1.5 observation-equivalents?

Historical tail estimates are sensitive to the window, quantile convention and scarcity of extremes.

Theory
------
Imagine sorting the days from worst loss to best. Value at risk (VaR) marks where the bad end of the
list begins. Expected shortfall (ES) asks how large the losses in that part of the list average.
Making the very worst day twice as bad can change the average without changing the boundary. Neither
number is a maximum possible loss.

This lab shows two ways to average near the boundary. One includes every loss at or above the
interpolated cutoff; ties can give more than 5% of days a full vote. Exact historical ES instead
fills exactly 5% of the available weight, splitting the last portion equally among losses tied at
the boundary.

In the student tape, the three largest losses are 12.5%, 6.25%, 6.25%. The inclusive mean uses all
three (8.333%). Exact 5% ES uses one full 12.5% loss and half a 6.25% loss, giving 10.417%. The half
is divided equally between the two tied dates. It is probability weight, not an extra observed day
or evidence that the tail estimate is precise.

Run the optional synthetic case with the same two worst losses, 12% and 4%, and zero losses
on the other days. At 95% confidence, \(n\) observed losses provide tail mass \(m=0.05n\).
With 10 days, only half of the worst day is admitted, but it gets all the normalized
tail weight. With 20 days, one full day is admitted and ES still equals the worst loss.
With 40 days, both losses contribute:
\[
\mathrm{ES}_{5\%}=\frac{12\%+4\%}{2}=8\%.
\]
The lower number reflects changed empirical weights, not milder observed extremes or
evidence that 40 days is enough to estimate future tail risk.
"""

import sys

import lab
import pandas as pd
import quant_input as q
from tail_risk import ALPHA, empirical_tail

CAPABILITY = (
    "yf.download + tail losses",
    "Separate historical VaR from expected shortfall",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    loss = -100 * q.returns(frame)
    cut = loss.quantile(1 - ALPHA)
    tail = loss.where(loss.ge(cut))
    estimates = {
        asset: empirical_tail(series, alpha=ALPHA) for asset, series in loss.items()
    }
    exact_mass = ALPHA * len(loss)
    return q.by_asset(
        {
            "VaR 95 %": cut,
            "Tail mean %": tail.mean(),
            "Tail days": tail.count(),
            "Exact ES 5% tail %": {
                asset: estimate[1] for asset, estimate in estimates.items()
            },
            "Exact tail mass (days)": {asset: exact_mass for asset in estimates},
        }
    )


def sample_size_case():
    """Hold the two worst losses fixed while extending the tape with flat days."""
    rows = []
    for n in (10, 20, 40):
        losses = [12.0, 4.0] + [0.0] * (n - 2)
        _, es, weights = empirical_tail(losses)
        rows.append((n, ALPHA * n, losses[0], losses[1], 100 * weights[0], es))
    return pd.DataFrame(
        rows,
        columns=[
            "Observations",
            "Tail mass (days)",
            "Worst loss %",
            "Second-worst loss %",
            "Worst day share of ES weight %",
            "Exact ES %",
        ],
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--sample-size-case"]:
        print("Original synthetic data: two fixed extreme losses and more flat days.")
        print(
            sample_size_case().to_string(index=False, float_format=lambda x: f"{x:.2f}")
        )
    else:
        lab.run(__file__, fetch, explore)
