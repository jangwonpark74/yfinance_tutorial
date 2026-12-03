r"""Solve a two-asset minimum-variance allocation

When does a long-only minimum-variance solution land on a boundary?

Read the saved adjusted closes for SPY, TLT in date order.
Solve the quadratic analytically. Compare the unrestricted solution, long-only weights and a long-only mix with each asset capped at 70%.

Move the cap from 70% to 60%. Which limit binds, and how much estimated volatility does it add?

The unconstrained solution can short or lever; it is a comparison, not a suggested allocation.

Theory
------
Which stock–bond mix gave the smallest swings in this sample? A bond can help even if its own price
moves around, because what matters is how it moves with stocks. Call the stock weight w; the rest
goes into bonds. Their separate variances are a and b, and c measures how their returns move
together. The variance of the mix is \(w^2a+(1-w)^2b+2w(1-w)c\).

At the bottom of that curve, shifting a little money either way no longer reduces variance. The
unconstrained stock weight there is \(w=\frac{b-c}{a+b-2c}\). The denominator measures variation in
the difference between stock and bond returns. If that difference never varies, the curve is flat
and risk alone can't pick a unique mix. Otherwise, if the bottom lies outside the allowed range, the
nearer boundary gives the smallest feasible variance.

Use the same labeled asset order for the weights and the covariance matrix; otherwise the weights
can be correct while the reported risk is wrong. A common change of return units rescales every
covariance but cannot change the optimal weights. Test curvature relative to the covariance scale,
not against a fixed cutoff in the original units. Reject an invalid covariance rather than calling a
materially negative quadratic form zero risk. With two fully invested assets and a 70% cap on each,
the feasible stock weight is 30% to 70%. A floor at 30% stock therefore means the bond cap is
binding. Compare the constrained volatility with the long-only minimum under identical inputs. A cap
can raise that in-sample minimum or leave it unchanged; it cannot improve this particular objective
by shrinking the feasible set.
"""

import lab
import numpy as np
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download + min variance",
    "Solve a two-asset minimum-variance allocation",
    3,
)


def fetch():
    return q.adjusted("SPY", "TLT")


def solve(s, cap=0.70):
    if not 0.5 <= cap <= 1:
        raise ValueError("two fully invested assets require a cap from 50% to 100%")
    assets = ["SPY", "TLT"]
    if (
        s.shape != (2, 2)
        or set(s.index) != set(assets)
        or set(s.columns) != set(assets)
    ):
        raise ValueError("need covariance rows and columns labeled SPY and TLT")
    matrix = s.loc[assets, assets].to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(matrix).all():
        raise ValueError("need a finite covariance matrix")
    scale = np.abs(matrix).max()
    tolerance = 16 * np.finfo(float).eps
    if scale == 0:
        raise ValueError("no identifiable variance curvature")
    matrix = matrix / scale
    if not np.allclose(matrix, matrix.T, rtol=0, atol=tolerance):
        raise ValueError("need a symmetric covariance matrix")
    matrix = (matrix + matrix.T) / 2
    if np.linalg.eigvalsh(matrix)[0] < -tolerance:
        raise ValueError("need a positive semidefinite covariance matrix")
    a, b, c = matrix[0, 0], matrix[1, 1], matrix[0, 1]
    denom = a + b - 2 * c
    if denom <= tolerance:
        raise ValueError("no identifiable variance curvature")
    w = (b - c) / denom
    long_only = np.clip(w, 0, 1)
    bounded = np.clip(w, 1 - cap, cap)
    long_bound = "SPY floor" if w < 0 else "TLT floor" if w > 1 else "None"
    cap_bound = (
        "Both caps"
        if cap == 0.5
        else "TLT cap" if w < 1 - cap else "SPY cap" if w > cap else "None"
    )

    def volatility(x):
        v = np.array([x, 1 - x])
        return 100 * np.sqrt(252) * np.sqrt(scale) * np.sqrt(max(0, v @ matrix @ v))

    reference = volatility(long_only)
    rows = []
    for label, x, bound in [
        ("Equal", 0.5, "Not optimized"),
        ("Unconstrained", w, "No limits"),
        ("Long only", long_only, long_bound),
        ("Capped long only", bounded, cap_bound),
    ]:
        fitted_vol = volatility(x)
        rows.append(
            {
                "Model": label,
                "SPY %": 100 * x,
                "TLT %": 100 * (1 - x),
                "Vol %": fitted_vol,
                "Weight cap %": 100 * cap if label == "Capped long only" else np.nan,
                "Limit clipping the optimum": bound,
                "Vol vs long only pp": fitted_vol - reference,
            }
        )
    return pd.DataFrame(rows)


def explore(frame):
    return solve(q.returns(frame)[["SPY", "TLT"]].cov())


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
