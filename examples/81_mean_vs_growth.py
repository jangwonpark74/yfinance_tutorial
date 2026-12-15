r"""Choose a return estimate for the optimizer

Is the return investors compounded the same number that goes into a mean–variance objective?

From the same adjusted marks, calculate annualized arithmetic means and geometric growth on a 252-observation year.

Give one ETF alternating gains and losses of equal percentage size. Compare its arithmetic estimate with its ending wealth.

Annualized estimates describe this sample, not a promised next-year return. The 252-session convention is not an exact calendar CAGR.

Theory
------
**Match the average to the question.** For a single period, take the arithmetic mean of
returns. To describe the growth of an investment over many periods, compound the returns
first. A 10% gain and a 10% loss average zero but leave only $99 of an initial $100.

For n daily returns compare \(252\bar r\) with \(\exp((252/n)\sum_t\log(1+r_t))-1\). Averaging before compounding answers a different question from following one dollar through the tape.

**Desk check: can growth exceed the arithmetic estimate?** Yes, for the two annualized columns here. An ETF earning exactly 0.1% each session has no volatility drag. Its arithmetic estimate is 25.2%; its compounded 252-session growth is 28.643%. The arithmetic–geometric inequality compares averages at the same compounding frequency. This table compares linear annualization with annual compounding, so the ordering alone does not diagnose an error.
"""

import lab
import modern_portfolio as m
import numpy as np
import pandas as pd
import quant_input as q
import yfinance as yf

CAPABILITY = (
    "Ticker.history · adjusted Close",
    "Arithmetic mean vs compounded growth",
    2,
)


def fetch():
    closes = {}
    for symbol in m.ASSETS:
        bars = yf.Ticker(symbol).history(
            start="2023-01-01",
            end="2025-01-01",
            interval="1d",
            auto_adjust=True,
            actions=False,
        )
        closes[symbol] = lab.dated(bars).set_index("Date")["Close"]
    return pd.DataFrame(closes).rename_axis("Date").reset_index()


def explore(frame):
    r = m.returns(frame)
    return q.by_asset(
        {
            "Returns": pd.Series(len(r), index=r.columns),
            "Arithmetic %": 100 * m.YEAR * r.mean(),
            "Growth %": 100 * np.expm1(m.YEAR * np.log1p(r).mean()),
        }
    )


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
