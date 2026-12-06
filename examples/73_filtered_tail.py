r"""Replay old shocks at today’s volatility

At the close, how would the portfolio’s next-session loss limit change if old shocks were expressed in today’s risk units?

Build the same 60/40 portfolio loss for every pair of adjacent adjusted closes. Forecast its 95% value-at-risk and expected shortfall from the preceding 125 losses.
For the second forecast, divide each old loss by the daily volatility forecast that preceded it. Multiply by the volatility forecast for the next session, rank the rescaled losses, and keep the same tail mass and evaluation dates.

Choose a forecast row and change only its outcome close in a copy of the input. Which columns must stay fixed for that row? On the following row, which volatility can now react? Then run --scale-case to separate re-ranking historical shocks from changing only the forecast volatility.

This filter changes the scale of past portfolio shocks, not their supply. It does not invent an unprecedented crash or model changing stock–bond dependence separately. The realized loss is not an input to its own forecast.

Theory
------
Was a 3% loss large for the market conditions at the time? If the daily volatility forecast
available before that loss was 1.5%, the loss was twice that day's risk scale. To reuse a shock of
the same size relative to risk when the next session's forecast is 0.5%, make it a 1% loss scenario.
Do this for each past loss before measuring the tail.

Use the risk estimate made before each historical loss, so a shock can't raise its own yardstick.
This method assumes old shocks measured in volatility units remain relevant. Rescaling history can't
supply a type of crisis the window never contained.

For historical loss \(L_i\), prior volatility \(\sigma_i\), and next-session forecast
volatility \(\sigma_*\), the new scenario is \(L_i^*=(L_i/\sigma_i)\sigma_*\).
Dividing by different historical volatilities can change ranks and tail weights.
Multiplying all standardized shocks by the same positive \(\sigma_*\) preserves those
ranks and weights, and scales VaR and ES by the same factor.

In the five-row fictional exercise, use losses of 5%, 4%, 1%, 0%, and −1%, with prior
volatilities of 2.5%, 0.5%, 1%, 1%, and 1%, respectively. These volatilities are stipulated,
not estimated from five rows. Use an illustrative 30% tail (1.5 scenario-days), not the
replay's 5%. Raw history gives 4% VaR and 4.667% ES. At 1% forecast volatility, the
4% historical loss becomes the largest scenario at 8%, and the 5% loss becomes the fractional
cutoff at 2%. VaR falls to 2% while ES rises to 6%. Doubling only the forecast volatility
raises them to 4% and 12% without changing tail weights.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q
import tail_risk as risk

CAPABILITY = (
    "yf.download + filtered historical simulation",
    "Dated raw and volatility-scaled VaR/ES forecasts",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def scale_case():
    """Hold the historical tape fixed and distinguish ranking from scaling."""
    losses = np.array([5.0, 4.0, 1.0, 0.0, -1.0])
    prior = np.array([2.5, 0.5, 1.0, 1.0, 1.0])
    rows = []
    for model, scenarios in [
        ("Raw", losses),
        ("Filtered at 1%", risk.scale_scenarios(losses, prior, 1.0)),
        ("Filtered at 2%", risk.scale_scenarios(losses, prior, 2.0)),
    ]:
        var, es, weights = risk.empirical_tail(scenarios, alpha=0.30)
        rows.append(
            {
                "Model": model,
                "VaR %": var,
                "ES %": es,
                "5% historical loss tail share %": 100 * weights[0],
                "4% historical loss tail share %": 100 * weights[1],
            }
        )
    return pd.DataFrame(rows)


def explore(frame, *, expected_sessions=None):
    return risk.forecasts(frame, expected_sessions=expected_sessions)


if __name__ == "__main__":
    if sys.argv[1:] == ["--scale-case"]:
        print(
            "Original synthetic teaching data | illustrative 30% tail (1.5 scenario-days)"
        )
        print(scale_case().to_string(index=False, float_format="{:.3f}".format))
    else:
        lab.run(__file__, fetch, explore)
