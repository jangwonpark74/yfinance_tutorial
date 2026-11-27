"""Test a fitted hedge ratio out of sample

Does a hedge fitted in an earlier period still reduce day-to-day dispersion?

Read the saved adjusted closes for SPY, QQQ in date order.
Fit QQQ beta to SPY on the first half, freeze it, and compare raw versus residual volatility on the remainder.

Change only the last test price. Which reported coefficient must stay unchanged?

The diagnostic omits financing, borrowing constraints, trading costs and basis risk.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + hedge validation",
    "Test a fitted hedge ratio out of sample",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ")


def explore(frame):
    r = q.returns(frame)
    split = len(r) // 2
    train = r.iloc[:split]
    test = r.iloc[split:]
    if min(len(train), len(test)) < 2:
        raise ValueError("need at least two returns in both calibration and holdout")
    v = train.SPY.var()
    if v <= 0:
        raise ValueError("benchmark must vary in training")
    beta = train.QQQ.cov(train.SPY) / v
    rows = []
    for label, d in [("Calibration", train), ("Holdout", test)]:
        residual = d.QQQ - beta * d.SPY
        rows.append(
            {
                "Period": label,
                "Beta used": beta,
                "Raw vol %": 100 * np.sqrt(252) * d.QQQ.std(),
                "Residual vol %": 100 * np.sqrt(252) * residual.std(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
