"""Collect a small, symmetric-underlying-reference slice from one live option chain."""

import lab
import pandas as pd


def numeric_field(raw):
    """Read numeric values without interpreting flags as prices or volatility."""
    return pd.to_numeric(raw.mask(raw.map(pd.api.types.is_bool)), errors="coerce")


def iv_percentages(raw):
    """Reported positive IV and a comparison series; 1e-5 is a teaching flag, not a market floor."""
    raw = (
        raw.apply(numeric_field)
        if isinstance(raw, pd.DataFrame)
        else numeric_field(raw)
    )
    reported = 100 * raw.where(raw.gt(0) & raw.lt(float("inf")))
    return reported, reported.where(raw > 1e-5)


def near_strikes(
    stock, expiry, width=7, *, reference_side=None, allow_empty_side=False
):
    """Choose nearby listed strikes; accept a one-sided response only by explicit opt-in."""
    chain = stock.option_chain(expiry)
    spot = (chain.underlying or {}).get("regularMarketPrice")
    if pd.api.types.is_bool(spot) or not spot or not (0 < spot < float("inf")):
        raise ValueError("missing positive underlying quote")
    fields = ["strike", "bid", "ask", "volume", "openInterest", "impliedVolatility"]
    sides = []
    for name, table in (("call", chain.calls), ("put", chain.puts)):
        if allow_empty_side and isinstance(table, pd.DataFrame) and table.empty:
            continue
        if reference_side is None or name == reference_side:
            lab.check(table)
        part = table.reindex(columns=fields).copy()
        part["Side"] = name
        sides.append(part)
    if not sides:
        raise ValueError(f"no option contracts returned for {expiry}")
    rows = pd.concat(sides, ignore_index=True)
    rows["strike"] = lab.usable_prices(numeric_field(rows["strike"]))
    reference = (
        rows if reference_side is None else rows.loc[rows["Side"].eq(reference_side)]
    )
    strikes = reference["strike"]
    strikes = (
        strikes.loc[strikes.gt(0) & strikes.lt(float("inf"))]
        .drop_duplicates()
        .sort_values()
    )
    if strikes.empty:
        raise ValueError(f"no valid strikes for {expiry}")
    nearest = strikes.loc[(strikes - spot).abs().nsmallest(width).index]
    return rows.loc[rows["strike"].isin(nearest)].assign(Expiry=expiry, Spot=spot)
