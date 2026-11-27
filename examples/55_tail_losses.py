"""Separate historical VaR from expected shortfall

Where does the loss tail begin, and how severe were the days beyond it?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Estimate a one-day 95th loss percentile, then average the observed losses at or above it.

Try a 99% cutoff. How many observations support the tail mean now?

Historical tail estimates are sensitive to the window, quantile convention and scarcity of extremes.
"""

import lab
import quant_input as q

CAPABILITY = (
    "yf.download + tail losses",
    "Separate historical VaR from expected shortfall",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    loss = -q.returns(frame)
    cut = loss.quantile(0.95)
    tail = loss.where(loss.ge(cut))
    return q.by_asset(
        {
            "VaR 95 %": 100 * cut,
            "Tail mean %": 100 * tail.mean(),
            "Tail days": tail.count(),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
