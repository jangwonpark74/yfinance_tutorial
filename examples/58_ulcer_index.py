"""Measure persistent drawdown with the Ulcer Index

Can two assets with similar worst losses differ in how much time they spend near the bottom?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Measure drawdowns at every date and take their root mean square.

Extend a trough with repeated unchanged prices. Which risk measure changes?

Depths are positive magnitudes and use peaks seen within this sample only.

Theory
------
Compare four observations with drawdowns of 0%, −10%, 0%, 0% against 0%, −10%, −10%, −10%.
Both paths reach the same maximum depth. Their root-mean-square drawdowns are 5% and about
8.66%, respectively, because the second investor spends longer below the peak. Squaring makes
deep days particularly costly, but zero-drawdown days still enter the denominator. This is a
summary of an underwater path, not the volatility of daily returns.
"""

import numpy as np
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + ulcer index",
    "Measure persistent drawdown with the Ulcer Index",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    p = q.prices(frame)
    dd = 100 * (p / p.cummax() - 1)
    return q.by_asset(
        {"Ulcer index %": np.sqrt(dd.pow(2).mean()), "Max depth %": -dd.min()}
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
