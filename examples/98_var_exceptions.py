"""Backtest rolling historical VaR exceptions

How often did losses exceed a threshold actually available before the day began?

Read the saved adjusted closes for SPY, QQQ, TLT, GLD in date order.
Estimate a 95th loss percentile from the preceding 126 observations and count strict breaches on subsequent dates.

Remove the shift and compare the breach counts. Explain why the resulting test is not prospective.

Frequency alone does not check clustering or loss severity. Short samples can differ from nominal coverage by chance.

Theory
------
An exception compares today’s loss with yesterday’s estimate of a high loss quantile. The
rolling 126-loss history must exclude today: otherwise a severe loss could raise the very
limit against which it is judged. Equality does not count as a breach here. The nominal 5% is
a long-run calibration target, not a quota for every window. One very severe breach and one
marginal breach count equally, so frequency alone cannot validate a reserve for tail
severity.
"""

import pandas as pd
import lab
import quant_input as q

CAPABILITY = (
    "yf.download + var exceptions",
    "Backtest rolling historical VaR exceptions",
    3,
)


def fetch():
    return q.adjusted("SPY", "QQQ", "TLT", "GLD")


def explore(frame):
    loss = -q.returns(frame)
    threshold = loss.shift().rolling(126, min_periods=126).quantile(0.95)
    valid = threshold.notna()
    counts = valid.sum()
    hits = (loss.gt(threshold) & valid).sum()
    return q.by_asset(
        {
            "Forecasts": counts,
            "Exceptions": hits,
            "Observed %": 100 * hits / counts.where(counts > 0),
            "Nominal %": pd.Series(5.0, index=counts.index),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
