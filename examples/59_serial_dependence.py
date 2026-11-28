"""Read a return autocorrelation profile

Do past SPY returns line up with returns one, five or ten observations later?

Read the saved adjusted closes for SPY in date order.
Correlate each lagged return series with its unshifted counterpart and keep the overlap count.

Compare the profile for returns and absolute returns. Which pattern survives?

Scanning many lags increases the chance of finding an apparently interesting coefficient.

Theory
------
At lag k, compare the return ending today with the return ending k observations earlier. The
first k returns have no partner, so larger lags are estimated from fewer pairs. Positive
correlation means above-average moves tend to line up with earlier above-average moves and
below with below; it is not the fraction of days on which the signs match. A large sample
reading among several inspected lags may arise by chance.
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


def explore(frame):
    r = q.returns(frame)["SPY"]
    rows = []
    for lag in (1, 2, 5, 10):
        pairs = pd.concat([r, r.shift(lag)], axis=1).dropna()
        rows.append(
            {
                "Lag": lag,
                "Pairs": len(pairs),
                "Correlation": pairs.iloc[:, 0].corr(pairs.iloc[:, 1]),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
