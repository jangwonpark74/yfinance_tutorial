"""Look for volatility clustering

Can return directions be hard to predict while large moves still cluster?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Compare lag-one correlations of signed and absolute daily returns.

Replace absolute returns with squared returns and compare sensitivity to a single extreme.

These descriptive coefficients do not establish a profitable trading rule.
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
