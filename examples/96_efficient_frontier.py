r"""Draw the efficient frontier

Which portfolios survive when a saver wants more return and less risk?

Order all feasible grid portfolios from lower to higher volatility. At equal risk inspect the higher mean first. Keep only new highs in estimated mean.

Pick an omitted grid point and identify a retained portfolio with no more risk and at least as much return.

This is the nondominated boundary of a finite grid under historical estimates, not the exact continuous frontier or a forecast.

Theory
------
**Eliminate dominated portfolios.** Look for another feasible mix with at least as much
estimated return and no more volatility. If it improves either measure strictly, it dominates
the original mix. Remove those dominated points to reveal the frontier.

Read the frontier from its minimum-risk end toward its maximum-mean end. A mix returning 6% at 10% volatility dominates one returning 5% at 10%; it need not dominate one returning 5% at 8%. Plot volatility on a numerical horizontal axis and return on the vertical axis.

**Desk check: how much mean buys the next unit of risk?** Between adjacent frontier rows, divide the change in mean by the change in volatility. That is the incremental trade-off between those two books. It is not the Sharpe ratio, whose line starts at cash. Compare the weights as well: a small improvement in estimated mean may require a large change in holdings. This frontier charges nothing for that trade.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = ("yf.download · Adj Close", "Draw the efficient frontier", 3)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    g = m.grid(m.returns(frame))
    return pd.DataFrame([m.report(row) for _, row in m.efficient(g).iterrows()])


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
