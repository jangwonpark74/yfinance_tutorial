"""Capstone: audit a walk-forward ETF allocation

Can you compare a forecast-driven allocation with a fair baseline after costs, without using future prices?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
After a 63-return warm-up, form inverse-volatility targets every 21 sessions and compare them with equal weights on exactly the same dates.

Export the scorecard. Raise the one-way fee for both books, then explain any change in their net-return gap using the traded-notional column.

Two years of four US-listed ETFs is a teaching sample, not evidence of robust alpha. Bps fees are assumed, adjusted prices can be revised, and no taxes, impact or funding yield are modeled.

Theory
------
Trace one rebalance backward before reading its return. For a return at row i, the 63-return
estimation window ends at i−2. Row i−1 is left out so that the target can be decided before
it takes effect. The account then lets weights drift between scheduled trades. Equal weight
faces the same dates and fee per dollar traded, but not necessarily the same fee bill: its
orders can have different sizes. Compare net wealth and drawdown against initial cash, not
just the two gross returns.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + walkforward audit",
    "Capstone: audit a walk-forward ETF allocation",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    targets = []
    dates = []
    for i in range(64, len(r), 21):
        history = r.iloc[i - 64 : i - 1]
        vol = history.std()
        if (vol <= 0).any():
            raise ValueError("undefined inverse-vol target")
        inv = 1 / vol
        targets.append(inv / inv.sum())
        dates.append(r.index[i])
    if not dates:
        raise ValueError("need at least 65 return observations")
    allocation = pd.DataFrame(targets, index=dates)
    equal = pd.DataFrame(1 / len(r.columns), index=dates, columns=r.columns)
    test = r.loc[dates[0] :]
    rows = []
    for name, weights in [("Inverse volatility", allocation), ("Equal weight", equal)]:
        book = q.account(test, weights, cost_bps=10)
        wealth = (1 + book.Net).cumprod()
        peak = wealth.cummax().clip(lower=1)
        drawdown = wealth / peak - 1
        rows.append(
            {
                "Policy": name,
                "From (return end)": test.index[0],
                "Through": test.index[-1],
                "Rebalances": len(dates),
                "One-way fee bp": 10,
                "Gross %": 100 * ((1 + book.Gross).prod() - 1),
                "Net %": 100 * (wealth.iloc[-1] - 1),
                "Worst drawdown %": 100 * drawdown.min(),
                "Traded wealth multiples": book.Traded.sum(),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
