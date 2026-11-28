"""Read a return autocorrelation profile

Do the direction and size of past SPY moves show the same serial pattern?

Read the saved adjusted closes for SPY in date order.
Correlate lagged signed returns and lagged absolute returns on exactly the same pairs.

Compare the profile for returns and absolute returns. Which pattern survives?

Scanning many lags increases the chance of finding an apparently interesting coefficient.

Theory
------
At lag k, compare the return ending today with the return ending k observations earlier. The
first k returns have no partner, so larger lags are estimated from fewer pairs. Positive
correlation means above-average moves tend to line up with earlier above-average moves and
below with below; it is not the fraction of days on which the signs match. A large sample
reading among several inspected lags may arise by chance.

Taking absolute values ignores direction. Positive magnitude correlation means large
moves tend to be paired with large moves and small with small at that lag. The signs
can alternate even while magnitudes cluster. Blank a correlation with fewer than
three pairs or a constant side: with just two nonconstant pairs Pearson correlation
is always +1 or −1. Three pairs is a display rule, not enough evidence for a signal.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + serial dependence",
    "Read a return autocorrelation profile",
    3,
)


def fetch():
    return q.adjusted("SPY")


def paired_correlation(left, right):
    if len(left) < 3 or left.nunique() < 2 or right.nunique() < 2:
        return float("nan")
    return left.corr(right)


def explore(frame):
    r = q.returns(frame)["SPY"]
    rows = []
    for lag in (1, 2, 5, 10):
        pairs = pd.concat({"Current": r, "Prior": r.shift(lag)}, axis=1).dropna()
        current, prior = pairs["Current"], pairs["Prior"]
        rows.append(
            {
                "Lag": lag,
                "Pairs": len(pairs),
                "Correlation": paired_correlation(current, prior),
                "Absolute return correlation": paired_correlation(current.abs(), prior.abs()),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
