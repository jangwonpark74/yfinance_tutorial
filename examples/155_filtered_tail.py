"""Replay old shocks at today’s volatility

At the close, how would the portfolio’s next-session loss limit change if old shocks were expressed in today’s risk units?

Build the same 60/40 portfolio loss for every pair of adjacent adjusted closes. Forecast its 95% value-at-risk and expected shortfall from the preceding 125 losses.
For the second forecast, divide each old loss by the daily volatility forecast that preceded it. Multiply by the volatility forecast for the next session, rank the rescaled losses, and keep the same tail mass and evaluation dates.

Choose a forecast row and change only its outcome close in a copy of the input. Which columns must stay fixed for that row? On the following row, which volatility can now react?

This filter changes the scale of past portfolio shocks, not their supply. It does not invent an unprecedented crash or model changing stock–bond dependence separately. The realized loss is not an input to its own forecast.

Theory
------
Filtering separates a shock’s size in volatility units from the scale of the forecast day.
Divide each historical portfolio loss by the volatility estimate available before that loss,
then multiply by the volatility now forecast for the next session. A 3% loss in a
1.5%-volatility market becomes a 1% scenario at today’s 0.5% volatility. Using the old shock
to inflate its own denominator would make large surprises appear artificially ordinary. The
method relies on the standardized shocks remaining representative; rescaling cannot supply a
crisis absent from the window.
"""
import lab
import quant_input as q
import tail_risk as risk

CAPABILITY = ('yf.download + filtered historical simulation', 'Dated raw and volatility-scaled VaR/ES forecasts', 3)


def fetch():
    return q.adjusted('SPY', 'TLT')


def explore(frame):
    return risk.forecasts(frame)


if __name__ == '__main__':
    lab.run(__file__, fetch, explore)
