"""Allocate by inverse standalone volatility

How does inverse volatility redistribute a fixed capital budget?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Invert sample standard deviations, normalize to a total of one, and compare with equal dollars.

Measure contributions with Lab 74 instead of assuming inverse volatility gives equal risk.

Full-window calibration is retrospective. The weights are not an out-of-sample performance result.
"""

import numpy as np
import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + inverse vol weights",
    "Allocate by inverse standalone volatility",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    vol = r.std()
    if (vol <= 0).any():
        raise ValueError("inverse volatility needs positive risk")
    inv = 1 / vol
    w = inv / inv.sum()
    return q.by_asset(
        {
            "Equal weight %": 100 / len(w) * pd.Series(1.0, index=w.index),
            "Inverse vol %": 100 * w,
            "Annual vol %": 100 * np.sqrt(252) * vol,
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
