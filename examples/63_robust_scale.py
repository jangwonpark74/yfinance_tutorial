r"""Compare robust and conventional volatility

How much does the risk estimate depend on extreme returns?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare sample standard deviation to a normal-consistent median absolute deviation.

Replace the last return with a hypothetical 15% loss and compare how both estimates change.

A robust estimate describes central dispersion and can understate the size of genuine tail exposures.

Theory
------
Would one extraordinary day change what you call a typical day? Standard deviation can move sharply
because it squares each distance from the average. Median absolute deviation (MAD) takes the middle
return, measures how far each day was from it, then takes the middle of those distances. The lab
multiplies MAD by 1.4826 so its scale matches standard deviation for normally distributed returns.

This measure is designed to resist an outlier, not to measure its damage. If most returns are
exactly zero, MAD can be zero even when one investor suffered a crash. Read the worst loss alongside
the typical scale.

The stress replaces the final observed return with −15% for each asset. It does not
add a day or rewrite any input prices. The historical estimates and the counterfactual
thus use the same number of returns. Both scales use the same \(\sqrt{252}\) convention; a
stress estimate is not a forecast and does not say the loss actually occurred.

**Worked case: the same MAD after a deeper loss.** Run `--tail-case` to compare seven
original synthetic returns in percent: −2, −1, −1, 0, +1, +1, +2. In the second path,
replace only −2% with −15%. The median stays at zero and the middle absolute deviation
stays at 1%. Both paths therefore report 23.54% annualized MAD volatility.

\[
m=\operatorname{median}_t(r_t), \qquad
\widehat{\sigma}_{\mathrm{MAD,ann}}
=\sqrt{252}\,(1.4826)\operatorname{median}_t\lvert r_t-m\rvert .
\]

The stressed path records a 15% worst single-session loss versus 2% before stress, and
its annualized sample volatility rises. Inspect central dispersion and adverse scenarios
separately: equal MAD does not imply equal loss exposure. The worst loss here is a
description of the seven inputs, not a frequency estimate, a loss limit, or a forecast.
"""

import sys

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + robust scale",
    "Compare robust and conventional volatility",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def scales(returns):
    mad = returns.sub(returns.median()).abs().median()
    scale = 100 * np.sqrt(252)
    return scale * returns.std(ddof=1), scale * 1.4826 * mad


def explore(frame):
    r = q.returns(frame)
    sample, mad = scales(r)
    stressed = r.copy()
    stressed.iloc[-1] = -0.15
    stress_sample, stress_mad = scales(stressed)
    return q.by_asset(
        {
            "Sample vol %": sample,
            "MAD vol %": mad,
            "Stress sample vol %": stress_sample,
            "Stress MAD vol %": stress_mad,
            "Sample change pp": stress_sample - sample,
            "MAD change pp": stress_mad - mad,
            "Replaced return end": r.index[-1],
            "Observations": len(r),
        }
    )


def tail_case():
    returns = pd.DataFrame(
        {
            "Base": [-0.02, -0.01, -0.01, 0.0, 0.01, 0.01, 0.02],
            "Deeper loss": [-0.15, -0.01, -0.01, 0.0, 0.01, 0.01, 0.02],
        }
    )
    sample, mad = scales(returns)
    return q.by_asset(
        {
            "Sample vol %": sample,
            "MAD vol %": mad,
            "Worst session return %": 100 * returns.min(),
            "Observations": len(returns),
        }
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["--tail-case"]:
        print(
            "Original synthetic data: seven returns with only the deepest loss changed."
        )
        print(
            tail_case().to_string(
                index=False, float_format=lambda value: f"{value:.2f}"
            )
        )
    else:
        lab.run(__file__, fetch, explore)
