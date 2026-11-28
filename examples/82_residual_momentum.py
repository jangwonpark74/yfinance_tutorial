"""Strip out market exposure before scoring momentum

How much of a recent QQQ move is left after applying an earlier market model?

Read the saved adjusted closes for SPY, QQQ in date order.
Fit an intercept and beta on 126 older returns; sum unexpected returns on the following 21 observations.

Compare the frozen model with a deliberately invalid fit on the score window. Why does the latter finish at zero?

A one-factor residual can still contain omitted-factor, sector and estimation risk.

Theory
------
Fit an intercept and SPY slope on the earlier window, then ask how much of each later QQQ
move the frozen relationship failed to explain. With an intercept of 0.1% per day, beta of
1.5 and a 1% SPY gain, a 2% QQQ gain leaves a +0.4 percentage-point residual. The column
accumulates these differences by addition; it is not compounded hedge wealth. A persistent
residual could reflect a changed market sensitivity rather than an independent source of
alpha.

The same-window column is a counterexample, not an alternative signal. An ordinary
least-squares fit with an intercept forces its own residuals to sum to zero, so
fitting on the scoring rows erases the final residual sum even if the frozen model
detects a large change. Do not use intermediate values from that column either:
their fitted coefficients already saw the end of the score window. The audit
withholds that diagnostic if the market return is constant during scoring.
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


def fit_market(window):
    market_variance = window.SPY.var()
    beta = window.QQQ.cov(window.SPY) / market_variance
    return window.QQQ.mean() - beta * window.SPY.mean(), beta


def explore(frame):
    r = q.returns(frame)
    train = r.iloc[-147:-21]
    score = r.iloc[-21:]
    if len(train) != 126 or train.SPY.var() <= 0:
        raise ValueError("need 126 varied calibration returns")
    alpha, beta = fit_market(train)
    fitted = alpha + beta * score.SPY
    same_window = float("nan")
    if score.SPY.var() > 0:
        invalid_alpha, invalid_beta = fit_market(score)
        same_window = 100 * (score.QQQ - (invalid_alpha + invalid_beta * score.SPY)).cumsum()
    return pd.DataFrame(
        {
            "Raw sum pp": 100 * score.QQQ.cumsum(),
            "Residual sum pp": 100 * (score.QQQ - fitted).cumsum(),
            "Invalid same-window sum pp": same_window,
            "Calibration end": train.index[-1],
            "Frozen intercept bp": 1e4 * alpha,
            "Frozen beta": beta,
        }
    ).reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
