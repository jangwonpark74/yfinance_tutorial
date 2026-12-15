r"""Change the estimation window, not the decision date

How sensitive is a portfolio to the amount of history used to fit it?

Fit the same utility rule using all eligible 2023 returns and the trailing half of those returns. Stop both fits before the last observed 2023 close.

Change a price early in 2023 but outside the short window. Which estimated allocation can react? Then change only a 2024 price.

Window sensitivity is not a contest to select the better window after looking at later returns. Different windows estimate different market histories.

Theory
------
**Change only the starting date.** End both estimation windows on the same day. The shorter
window gives recent events more influence. The longer one includes more observations, some of
which may come from quite different market conditions.

Hold the ETF universe, objective and weight grid fixed. The only intentional change is the set of returns used to estimate mean and covariance. Read both the first and last fit dates before interpreting a large change in capital weights.

**Desk check: translate disagreement into a trade.** To move between two fully invested books before costs, the fraction of capital to sell is half the sum of absolute weight differences. Switching from 100% stocks to 70% stocks and 30% gold requires selling 30% and buying 30%, not trading only 30% of gross notional. This measures sensitivity to the lookback, not a reason to choose whichever window later made more money.
"""

import lab
import modern_portfolio as m
import pandas as pd
import quant_input as q

CAPABILITY = (
    "yf.download · Adj Close",
    "Change the estimation window, not the decision date",
    3,
)


def fetch():
    return q.adjusted(*m.ASSETS)


def explore(frame):
    known = frame.loc[frame["Date"] <= "2023-12-31"]
    train, _ = m.formation(m.returns(known))
    rows = []
    for name, fit in (
        ("Full history", train),
        ("Recent half", train.iloc[-(len(train) // 2) :]),
    ):
        best = m.preference(m.grid(fit), 4)
        rows.append(
            {
                "Window": name,
                "Fit from": fit.index[0],
                "Fit through": fit.index[-1],
                "Returns": len(fit),
                **m.report(best),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
