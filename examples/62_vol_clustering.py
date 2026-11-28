"""Look for volatility clustering

Can return directions be hard to predict while large moves still cluster?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare lag-one correlations of signed and absolute daily returns.

Replace absolute returns with squared returns and compare sensitivity to a single extreme.

These descriptive coefficients do not establish a profitable trading rule.

Theory
------
Imagine a string of quiet days followed by a string of large moves whose signs are coin
flips. Knowing yesterday’s sign tells you little about today’s, but knowing yesterday’s
magnitude helps distinguish the quiet stretch from the turbulent one. Correlating adjacent
absolute returns tests that second idea without letting gains cancel losses. A stronger
magnitude correlation can therefore motivate a risk forecast while offering no reason to buy
rather than sell.
"""

import lab
import quant_input as q

CAPABILITY = ("yf.download + vol clustering", "Look for volatility clustering", 3)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    return q.by_asset(
        {
            "Signed lag 1": r.apply(lambda x: x.autocorr(1)),
            "Magnitude lag 1": r.abs().apply(lambda x: x.autocorr(1)),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
