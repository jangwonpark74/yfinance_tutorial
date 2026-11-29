r"""Compare robust and conventional volatility

How much does the risk estimate depend on extreme returns?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare sample standard deviation to a normal-consistent median absolute deviation.

Replace the last return with a hypothetical 15% loss and compare how both estimates change.

A robust estimate describes central dispersion and can understate the size of genuine tail exposures.

Theory
------
Sample volatility squares deviations from the mean; one exceptional return can dominate it.
Median absolute deviation instead finds the typical distance from the median return. The
multiplier 1.4826 puts MAD on the standard-deviation scale for a normal distribution; it is
not a universal conversion for heavy tails. For instance, a series with most days exactly
flat can have zero MAD and still contain a large crash. Robust does not mean comprehensive.

The stress replaces the final observed return with −15% for each asset. It does not
add a day or rewrite any input prices. The historical estimates and the counterfactual
thus use the same number of returns. Both scales use the same \(\sqrt{252}\) convention; a
stress estimate is not a forecast and does not say the loss actually occurred.
"""

import numpy as np
import lab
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
    return q.by_asset({
        "Sample vol %": sample,
        "MAD vol %": mad,
        "Stress sample vol %": stress_sample,
        "Stress MAD vol %": stress_mad,
        "Sample change pp": stress_sample - sample,
        "MAD change pp": stress_mad - mad,
        "Replaced return end": r.index[-1],
        "Observations": len(r),
    })


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
