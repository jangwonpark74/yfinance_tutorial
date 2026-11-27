"""USD close and next-fiscal-year consensus snapshot for the valuation labs."""

import pandas as pd
import yfinance as yf

import lab


def snapshot(symbol):
    stock = yf.Ticker(symbol)
    # Exclude today's session, even if it has already closed, to avoid partial bars.
    end = pd.Timestamp.now(tz="America/New_York").normalize()
    bars = lab.check(
        stock.history(
            start=(end - pd.Timedelta(days=14)).date(),
            end=end.date(),
            auto_adjust=False,
        )
    )
    estimates = lab.check(stock.get_earnings_estimate(methodology="normalized"))
    fy = estimates.loc["+1y"]
    if (
        stock.get_history_metadata().get("currency") != "USD"
        or fy["currency"] != "USD"
        or fy["methodology"] != "normalized"
    ):
        raise ValueError("expected USD prices and USD normalized EPS")
    return {
        "Ticker": symbol,
        "Session": bars.index[-1].date().isoformat(),
        "Close": bars["Close"].iloc[-1],
        "Horizon": "+1y",
        "Basis": "normalized USD",
        **fy.reindex(["low", "avg", "high"]).to_dict(),
    }
