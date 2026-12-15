r"""Which sleeve creates tracking risk?

Does the equity sleeve add tracking risk or offset deviations made by bonds?

Form equity and bond active contributions using each book’s own weights. Take each contribution’s sample covariance with total active return.

Make the two active streams exact opposites. What happens to total tracking variance?

Contributions are in squared basis points per observed interval, not annualized tracking-error percentages. A short sample is noisy.

Theory
------
**Allocate active variance through covariance.** Add the equity and bond contributions to get
total active return. Take the covariance of each contribution with that total. The two
covariances add to total active variance, including the effect of the holdings moving
together. An offsetting holding can have a negative contribution.

If equity and bonds contribute +2 and −2 points on one date and reverse the next, both fluctuate but total active return is zero. Adding their standalone variances would invent tracking risk.
"""

import institutional_desk as d
import lab
import pandas as pd

CAPABILITY = ("yf.download + tracking variance", "Variance contribution", 3)


def fetch():
    return d.capture(d.FUNDS)


def explore(frame):
    r, p, b = d.sleeves(frame)
    if len(r) < 2:
        raise ValueError("sample covariance needs at least two observed returns")
    a = 10000 * (p - b)
    e = 10000 * (0.7 * r.QQQ - 0.6 * r.SPY)
    f = 10000 * (0.3 * r.TLT - 0.4 * r.IEF)
    return pd.DataFrame(
        {
            "Sleeve": ["Equity", "Treasury"],
            "Variance contribution": [e.cov(a), f.cov(a)],
            "Total tracking variance": a.var(),
            "Intervals": len(a),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
