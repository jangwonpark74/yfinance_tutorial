"""One SPY chain snapshot, deterministic strike selection, and paper-ticket conventions."""

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import lab
import numpy as np
import pandas as pd
import yfinance as yf
from chain_input import iv_percentages

SHARES = 100  # one standard, unadjusted SPY option contract
FEE = 0.65  # assumed USD per option contract opened; no exit fees
NY = ZoneInfo("America/New_York")


def nearest(rows, spot, ratio):
    """Choose by distance, never by IV or premium. Ties go to the lower strike."""
    if ratio < 1:
        rows = rows.loc[rows.Side.eq("put") & rows.strike.lt(spot)]
    elif ratio > 1:
        rows = rows.loc[rows.Side.eq("call") & rows.strike.gt(spot)]
    strikes = rows.strike.dropna().unique()
    if not len(strikes):
        raise ValueError(f"no listed strike for {ratio:.0%} of spot")
    return min(strikes, key=lambda k: (abs(k - ratio * spot), k))


def capture(*, targets=(0.96, 0.98, 1.0, 1.02, 1.04), history=False, now=None):
    """Retrieve an actual listed expiry; reject a spot timestamp after capture."""
    if now is not None and now.utcoffset() is None:
        raise ValueError("capture clock must have a timezone")
    today = (datetime.now(NY) if now is None else now.astimezone(NY)).date()
    stock = yf.Ticker("SPY")
    days = {e: (date.fromisoformat(e) - today).days for e in stock.options}
    eligible = [e for e in days if 14 <= days[e] <= 45]
    if not eligible:
        raise ValueError("no listed SPY expiry within 14–45 calendar days")
    expiry = min(eligible, key=lambda e: (abs(days[e] - 30), e))
    response = stock.option_chain(expiry)
    received = (
        datetime.now(timezone.utc) if now is None else now.astimezone(timezone.utc)
    )
    underlying = response.underlying or {}
    spot, epoch = underlying.get("regularMarketPrice"), underlying.get(
        "regularMarketTime"
    )
    if (
        underlying.get("symbol") != "SPY"
        or not spot
        or not 0 < spot < np.inf
        or not epoch
    ):
        raise ValueError(
            "need a dated, positive SPY underlying quote from the chain response"
        )
    try:
        stamp = datetime.fromtimestamp(epoch, tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError) as exc:
        raise ValueError("need a valid SPY underlying quote timestamp") from exc
    if stamp > received:
        raise ValueError("SPY underlying quote timestamp is after the capture clock")
    parts = []
    for side, table in [("call", response.calls), ("put", response.puts)]:
        # Exclude minis and adjusted symbols with a nonstandard root/deliverable.
        symbol = f"SPY{pd.Timestamp(expiry):%y%m%d}{side[0].upper()}[0-9]{{8}}"
        regular = (
            table.contractSize.eq("REGULAR")
            & table.currency.eq("USD")
            & table.contractSymbol.str.fullmatch(symbol, na=False)
        )
        selected = table.loc[
            regular, ["contractSymbol", "strike", "bid", "ask", "impliedVolatility"]
        ].copy()
        encoded = selected.contractSymbol.str[-8:].astype(float) / 1000
        strikes = pd.to_numeric(selected.strike, errors="coerce")
        # Root, expiry and side match above; the encoded strike must also match the quote.
        matching = (strikes.gt(0) & strikes.eq(encoded)).fillna(False)
        if not matching.all():
            raise ValueError("regular SPY option symbol and reported strike must agree")
        parts.append(
            selected.drop(columns="contractSymbol").assign(strike=strikes, Side=side)
        )
    rows = pd.concat(parts, ignore_index=True)
    strikes = {nearest(rows, spot, ratio) for ratio in targets}
    quotes = (
        rows.loc[rows.strike.isin(strikes)]
        .assign(
            Ticker="SPY",
            Spot=spot,
            Expiry=expiry,
            **{"Chain date": today.isoformat(), "Spot time UTC": stamp.isoformat()},
        )
        .reset_index(drop=True)
    )
    if not history:
        return quotes
    # Exclude even the quote-session close: an intraday quote cannot know it yet.
    end = stamp.astimezone(NY).date()
    start = end - timedelta(days=65)
    bars = stock.history(
        start=start.isoformat(),
        end=end.isoformat(),
        interval="1d",
        auto_adjust=False,
        keepna=True,
        timeout=15,
    )
    closes = (
        lab.daily_panel(lab.dated(bars))
        .loc[lambda p: p.index < end.isoformat(), ["Close"]]
        .tail(21)
    )
    return pd.concat(
        [quotes, closes.reset_index().assign(Side="close", Ticker="SPY")],
        ignore_index=True,
    )


@dataclass
class Chain:
    rows: pd.DataFrame
    spot: float
    date: str
    spot_date: str
    expiry: str

    def strike(self, ratio):
        return nearest(self.rows, self.spot, ratio)

    def leg(self, side, strike):
        rows = self.rows.loc[self.rows.Side.eq(side) & self.rows.strike.eq(strike)]
        if rows.empty or pd.isna(rows.iloc[0].bid):
            raise ValueError(
                f"no usable two-sided {side} quote at {strike:g}; no substitute leg or ticket"
            )
        return rows.iloc[0]


def book(frame):
    """Do not combine tickers, expiries, captures or duplicate contracts."""
    if (
        not frame.Ticker.eq("SPY").fillna(False).all()
        or not frame.Side.isin(["call", "put", "close"]).all()
    ):
        raise ValueError("expected only SPY option legs or SPY close observations")
    rows = frame.loc[frame.Side.ne("close")].copy()
    meta = rows[["Spot", "Chain date", "Spot time UTC", "Expiry"]].drop_duplicates()
    if len(meta) != 1 or meta.isna().any().any():
        raise ValueError("need one chain snapshot and one row per side and strike")
    spot, as_of, stamp, expiry = meta.iloc[0]
    rows["strike"] = pd.to_numeric(rows["strike"], errors="coerce")
    strikes_ok = (rows.strike.gt(0) & rows.strike.lt(np.inf)).fillna(False)
    if not 0 < spot < np.inf or not strikes_ok.all():
        raise ValueError("expected finite positive spot and strikes")
    if rows.duplicated(["Side", "strike"]).any():
        raise ValueError("need one chain snapshot and one row per side and strike")
    if not lab.valid_session_dates(pd.Series([as_of, expiry])).all() or expiry <= as_of:
        raise ValueError("expected a real chain date and an unexpired listed expiry")
    stamp = datetime.fromisoformat(stamp)
    if stamp.tzinfo is None:
        raise ValueError("underlying reference time must have a timezone")
    spot_date = stamp.astimezone(NY).date()
    if not 0 <= (date.fromisoformat(as_of) - spot_date).days <= 4:
        raise ValueError(
            "underlying reference is future-dated or more than four calendar days old"
        )
    # An unreadable quote field is unavailable, not zero. An unreadable IV alone
    # must not discard an otherwise usable premium.
    for field in ("bid", "ask", "impliedVolatility"):
        raw = rows[field]
        rows[field] = pd.to_numeric(
            raw.mask(raw.map(pd.api.types.is_bool)), errors="coerce"
        )
    valid = rows.bid.gt(0) & rows.ask.ge(rows.bid) & rows.ask.lt(np.inf)
    rows[["bid", "ask"]] = rows[["bid", "ask"]].where(valid, axis=0)
    _, iv = iv_percentages(rows.impliedVolatility)
    rows["IV %"] = iv.where(valid)
    return Chain(rows, spot, as_of, spot_date.isoformat(), expiry)


def settlements(spot, *levels):
    """Plot kinks and break-evens at their actual prices, plus two illustrative tails."""
    return np.unique(
        [
            x
            for x in (spot - spot / 10, spot, spot + spot / 10, *levels)
            if np.isfinite(x) and x >= 0
        ]
    )
