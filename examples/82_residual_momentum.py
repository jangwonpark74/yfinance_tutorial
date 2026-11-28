"""Strip out market exposure before scoring momentum

How much of a recent QQQ move is left after applying an earlier market model?

Read the saved adjusted closes for SPY, QQQ in date order.
Fit an intercept and beta on 126 older returns; sum unexpected returns on the following 21 observations.

Fit the model on the score window itself. Why would summing the residuals then be uninformative?

A one-factor residual can still contain omitted-factor, sector and estimation risk.

Theory
------
Fit an intercept and SPY slope on the earlier window, then ask how much of each later QQQ
move the frozen relationship failed to explain. With an intercept of 0.1% per day, beta of
1.5 and a 1% SPY gain, a 2% QQQ gain leaves a +0.4 percentage-point residual. The column
accumulates these differences by addition; it is not compounded hedge wealth. A persistent
residual could reflect a changed market sensitivity rather than an independent source of
alpha.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + residual momentum",
    "Strip out market exposure before scoring momentum",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ")


def explore(frame):
    r = q.returns(frame)
    train = r.iloc[-147:-21]
    score = r.iloc[-21:]
    if len(train) != 126 or train.SPY.var() <= 0:
        raise ValueError("need 126 varied calibration returns")
    beta = train.QQQ.cov(train.SPY) / train.SPY.var()
    alpha = train.QQQ.mean() - beta * train.SPY.mean()
    fitted = alpha + beta * score.SPY
    return pd.DataFrame(
        {
            "Raw sum pp": 100 * score.QQQ.cumsum(),
            "Residual sum pp": 100 * (score.QQQ - fitted).cumsum(),
        }
    ).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
