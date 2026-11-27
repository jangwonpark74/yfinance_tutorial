"""Attribute a portfolio’s worst observed session

On the worst equal-weight portfolio day, did every sleeve lose money?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Select the worst portfolio date first; only then extract each asset’s contribution on that same date.

Verify the sum of contributions against one copy of the portfolio return, not the sum of the repeated portfolio column.

Historical worst day is an ex-post scenario, not a bound on future losses. Assumes equal weights at the start of the day.
"""

import lab
import quant_input as q

CAPABILITY = (
    "yf.download + stress attribution",
    "Attribute a portfolio’s worst observed session",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    r = q.returns(frame)
    portfolio = r.mean(axis=1)
    date = portfolio.idxmin()
    contrib = r.loc[date] / len(r.columns)
    return q.by_asset(
        {
            "Stress date": date,
            "Asset return %": 100 * r.loc[date],
            "Contribution pp": 100 * contrib,
            "Portfolio return %": 100 * portfolio.loc[date],
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
