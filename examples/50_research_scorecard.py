"""Build a coverage-gated ETF research scorecard

Can you export comparative risk and return without hiding incomplete price histories?

Fetch adjusted closes for SPY, QQQ, IWM and TLT. Select the final 21 shared panel date labels, not the last 21 valid prices separately for each asset.
Require 21 finite positive prices for a 20-interval return and sample volatility. Keep partial assets in the report with a reason and no performance figures.
Subtract the benchmark return in percentage points only if SPY also passes. Export all rows with --csv output/research_scorecard.csv, including the capture timestamp.

Blank an interior QQQ price, then blank an interior SPY price. Which absolute metrics survive and which benchmark-relative metrics disappear?

Panel coverage is not an exchange-calendar audit. Volatility is annualized using 252 observations; adjusted-price changes are descriptive, not simulated or executable portfolio returns.

Theory
------
Twenty adjacent daily returns require 21 closes, and their volatility depends on the
intermediate path. Two funds can have identical endpoint gains but very different daily
swings. The coverage gate makes both columns refer to the same complete interval instead of
ranking a shorter history. Excess here is subtraction: a 4% fund return against SPY’s 1% is
+3 percentage points, not the growth rate of a long-fund/short-SPY trading account.
"""

import pandas as pd
import yfinance as yf
import lab

CAPABILITY = ("yf.download + coverage gate", "Benchmark-relative ETF research CSV", 3)


def fetch():
    symbols = ["SPY", "QQQ", "IWM", "TLT"]
    raw = yf.download(
        symbols,
        period="3mo",
        auto_adjust=False,
        group_by="column",
        threads=2,
        progress=False,
        ignore_tz=True,
    )
    return lab.dated(lab.check(raw)["Adj Close"].reindex(columns=symbols))


def explore(frame):
    symbols = ["SPY", "QQQ", "IWM", "TLT"]
    prices = lab.daily_panel(frame).reindex(columns=symbols).tail(21)
    rows = []
    for ticker, price in prices.items():
        good = price.gt(0) & price.lt(float("inf"))
        n = int(good.sum())
        ready = n == 21
        ret = (price.iloc[-1] / price.iloc[0] - 1) * 100 if ready else None
        vol = (
            price.pct_change(fill_method=None).std(ddof=1) * 252**0.5 * 100
            if ready
            else None
        )
        rows.append(
            {
                "Ticker": ticker,
                "From": prices.index[0],
                "Through": prices.index[-1],
                "Usable closes": n,
                "Status": "complete" if ready else "insufficient coverage",
                "20-interval return %": ret,
                "Annualized vol %": vol,
            }
        )
    result = pd.DataFrame(rows).set_index("Ticker")
    returns = pd.to_numeric(result["20-interval return %"], errors="coerce")
    result["Excess vs SPY pp"] = returns - returns.loc["SPY"]
    return result.reset_index()


if __name__ == "__main__":
    lab.run(__file__, fetch, explore)
