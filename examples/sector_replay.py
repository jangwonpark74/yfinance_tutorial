"""Run one lesson's original explore() independently across US equity sectors."""

import argparse
import json
from datetime import datetime, timedelta, timezone

import lab
import pandas as pd
import trade_replay as tr
import yfinance as yf

# One listed ETF per S&P 500 sector, in fixed sector order, never return-ranked.
SECTORS = {
    "XLC": "Communication Services",
    "XLY": "Consumer Discretionary",
    "XLP": "Consumer Staples",
    "XLE": "Energy",
    "XLF": "Financials",
    "XLV": "Health Care",
    "XLI": "Industrials",
    "XLK": "Information Technology",
    "XLB": "Materials",
    "XLRE": "Real Estate",
    "XLU": "Utilities",
}
SNAPSHOT = lab.ROOT / "samples/sectors/us_sector_bars.json"
DISPLAY = [
    "Sector",
    "Ticker",
    "Filled round trips",
    "Net return %",
    "Daily entry return %",
    "Excess vs daily entry pp",
    "Passive hold % (before fees)",
    "Worst drawdown %",
]


def display_rows(summary):
    columns = DISPLAY + (
        ["Stress net return %"] if "Stress net return %" in summary else []
    )
    return summary[columns]


def validate_panel(frame):
    if set(frame.Ticker) != set(SECTORS):
        raise ValueError("need exactly one instrument per registered sector")
    # Use the original SPY replay's observed market dates, not weekdays or a filled grid.
    spy, _, mode = lab.unpack_sample(
        (lab.ROOT / "samples/138_ridge_cost_hurdle.json").read_bytes(),
        "138_ridge_cost_hurdle",
        lab.YAHOO,
    )
    if mode == lab.PROVIDER:
        raise ValueError("sector comparison needs a historical SPY reference")
    reference = pd.Index(spy.Date).sort_values()
    for ticker, bars in frame.groupby("Ticker"):
        if not tr.checked_bars(bars).index.equals(reference):
            raise ValueError(
                f"{ticker}: incomplete or different session calendar versus SPY"
            )


def load_panel():
    data = json.loads(SNAPSHOT.read_text(), object_pairs_hook=lab.unique_fields)
    stamp = data.get("captured_utc")
    try:
        instant = datetime.fromisoformat(stamp) if isinstance(stamp, str) else None
    except ValueError:
        instant = None
    if (
        data.get("provider") != lab.YAHOO
        or "scenario" in data
        or data.get("yfinance_version") != yf.__version__
        or instant is None
        or instant.utcoffset() != timedelta(0)
        or data.get("start_inclusive") != "2022-01-01"
        or data.get("end_exclusive") != "2026-01-01"
        or data.get("auto_adjust") is not False
        or data.get("currency") != "USD"
        or data.get("columns") != ["Date", *tr.FIELDS, "Ticker"]
        or not isinstance(data.get("rows"), list)
    ):
        raise ValueError(
            "sector snapshot needs the recorded Yahoo source, UTC time, USD price basis and columns"
        )
    if data["sectors"] != SECTORS:
        raise ValueError(
            "snapshot sector identities differ from the comparison universe"
        )
    frame = pd.DataFrame(data["rows"], columns=data["columns"])
    validate_panel(frame)
    return frame, stamp


def record_panel():
    yf.set_tz_cache_location(str(lab.ROOT / ".cache/yfinance"))
    parts = []
    for ticker in SECTORS:
        part = tr.bars(ticker)
        if not part.Ticker.eq(ticker).all():
            raise ValueError(f"{ticker}: mismatched download identity")
        parts.append(part)
    frame = pd.concat(parts, ignore_index=True)
    validate_panel(frame)  # never replace a good sample with a partial capture
    payload = {
        "provider": "Yahoo Finance via yfinance",
        "yfinance_version": yf.__version__,
        "captured_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "start_inclusive": "2022-01-01",
        "end_exclusive": "2026-01-01",
        "auto_adjust": False,
        "currency": "USD",
        "sectors": SECTORS,
        "columns": frame.columns.tolist(),
        "rows": frame.to_numpy().tolist(),
    }
    SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
    tmp = SNAPSHOT.with_suffix(".tmp")
    tmp.write_text(json.dumps(payload, allow_nan=False, separators=(",", ":")) + "\n")
    tmp.replace(SNAPSHOT)
    print(
        f"Recorded {len(frame):,} observed bars for {len(SECTORS)} sectors: {SNAPSHOT}"
    )


def compare(path, explore, frame, stamp):
    """One independent fit/decision, cash ledger and daily-entry comparator per ETF."""
    number = int(path.stem.split("_")[0])
    summaries, ledgers = [], []
    for ticker, sector in SECTORS.items():
        bars = frame.loc[frame.Ticker == ticker].copy()
        days = explore(bars)
        sessions = sorted(
            bars.loc[bars.Date.between("2025-01-01", "2025-12-31"), "Date"]
        )
        if not days.Ticker.eq(ticker).all() or days["Trade date"].tolist() != sessions:
            raise ValueError(
                f"Lab {number}, {ticker}: replay lost dates or instrument identity"
            )
        summary = tr.account_summary(days)
        summary["Daily entry return %"] = 100 * (
            summary["Benchmark ending USD"] / tr.START_USD - 1
        )
        adjusted = bars.set_index("Date")["Adj Close"]
        start = adjusted.loc[
            days["Signal date"].iloc[0]
        ]  # close immediately before first test session
        summary["Passive hold % (before fees)"] = 100 * (
            adjusted.loc[sessions[-1]] / start - 1
        )
        if "Stress equity USD" in days:
            summary["Stress net return %"] = 100 * (
                days["Stress equity USD"].iloc[-1] / tr.START_USD - 1
            )
        summaries.append(
            {
                "Lab": number,
                "Method": path.stem,
                "Sector": sector,
                **summary,
                "Captured UTC": stamp,
            }
        )
        ledgers.append(days.assign(Sector=sector, **{"Captured UTC": stamp}))
    return pd.DataFrame(summaries), pd.concat(ledgers, ignore_index=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Refresh only the shared sector sample. Lesson --sectors runs offline."
    )
    parser.add_argument(
        "--record",
        required=True,
        action="store_true",
        help="fetch all sector histories and replace the sector snapshot",
    )
    parser.parse_args()
    record_panel()
