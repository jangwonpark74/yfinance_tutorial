r"""Split participation into up and down markets

Did the manager participate more in the policy’s gains or its losses?

Group returns by the sign of the policy move. Divide the manager’s arithmetic mean by the policy’s mean within each group; display the count.

Give the manager a gain on every down-policy date. What sign does downside capture take?

This is arithmetic capture per observed interval, not a geometric monthly vendor statistic. Count flat intervals separately: a policy return within 1e-12 of zero in decimal units has no up/down direction. Its capture is undefined, even if the manager made money.

Theory
------
**Group periods by the benchmark’s direction.** Within each group, divide the manager’s mean
return by the policy portfolio’s mean return. On down days the denominator is negative. A
ratio between 0% and 100% means the manager lost less on average. A negative ratio means the
manager gained.

For policy moves of −1% and −3%, the mean is −2%. Manager moves of +2% and −4% average −1%, giving 50% downside capture. The manager still did worse on the second date: the ratio describes the group, not every loss.
"""

import institutional_desk as d
import lab
import numpy as np
import pandas as pd

CAPABILITY = ("yf.download + capture ratio", "Capture %", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    _, p, b = d.sleeves(frame)
    out = []
    for label, mask in [
        ("Up", b > d.RETURN_EPS),
        ("Down", b < -d.RETURN_EPS),
        ("Flat", b.abs() <= d.RETURN_EPS),
    ]:
        pm, bm = p[mask].mean(), b[mask].mean()
        out.append(
            (
                label,
                int(mask.sum()),
                100 * pm,
                100 * bm,
                100 * pm / bm if label != "Flat" and mask.any() else np.nan,
            )
        )
    return pd.DataFrame(
        out, columns=["Regime", "Dates", "Manager mean %", "Policy mean %", "Capture %"]
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
