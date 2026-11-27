"""Small CLI shared by the labs. Examples own the Yahoo call and the analysis."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf

ROOT = Path(__file__).resolve().parents[1]


def check(frame):
    if not isinstance(frame, pd.DataFrame) or frame.dropna(how="all").empty:
        raise ValueError("no rows available; check the endpoint, instrument and date range")
    return frame


def dated(frame):
    """Copy an exchange-local daily index to an ISO date column (not UTC dates)."""
    frame = check(frame).copy()
    frame.index = pd.DatetimeIndex(frame.index).strftime("%Y-%m-%d")
    return frame.rename_axis("Date").reset_index()


def daily_panel(frame):
    """One row per observed ISO session date, ordered before shifts or date comparisons."""
    panel = frame.set_index('Date')
    dates = pd.to_datetime(panel.index, format='%Y-%m-%d', errors='coerce')
    if (panel.empty or panel.index.inferred_type != 'string' or not panel.index.is_unique or dates.hasnans
            or not (panel.index == dates.strftime('%Y-%m-%d')).all()):
        raise ValueError('need unique observed session dates as real ISO YYYY-MM-DD labels')
    return panel.sort_index()


def evaluate(path, fetch, explore, *, live=False, record=False):
    sample = ROOT / "samples" / (Path(path).stem + ".json")
    if live or record:
        yf.set_tz_cache_location(str(ROOT / ".cache" / "yfinance"))
        frame = check(fetch())
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        mode = "Live Yahoo request"
    else:
        data = json.loads(sample.read_text())
        frame = pd.DataFrame(data["rows"], columns=data["columns"])
        stamp, mode = data["captured_utc"], "Saved Yahoo sample"
    result = check(explore(frame.copy()))
    if record:
        payload = {"captured_utc": stamp, "provider": "Yahoo Finance via yfinance",
                   "yfinance_version": yf.__version__, "lesson": sample.stem,
                   "columns": list(frame.columns),
                   "rows": json.loads(frame.to_json(orient="values", double_precision=15))}
        sample.parent.mkdir(exist_ok=True)
        tmp = sample.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")
        tmp.replace(sample)
    return result, stamp, mode


def run(path, fetch, explore):
    parser = argparse.ArgumentParser(description="Replay the saved sample unless live access is requested.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--live", action="store_true", help="fetch from Yahoo; keep the saved sample unchanged")
    mode.add_argument("--record", action="store_true", help="fetch and replace this lesson’s personal sample")
    parser.add_argument("--csv", type=Path, help="write all result rows, source mode and capture time")
    args = parser.parse_args()
    try:
        result, stamp, origin = evaluate(path, fetch, explore, live=args.live, record=args.record)
    except Exception as exc:
        prefix = "Live data unavailable" if args.live or args.record else "Cannot replay sample"
        parser.exit(1, f"{prefix}: {exc}\nNo fallback data was substituted.\n")
    print(f"{origin} | captured {stamp} | {len(result)} result rows")
    print(result.head(8).to_string(index=False, na_rep="—", float_format=lambda x: f"{x:,.3f}"))
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        result.assign(**{"Source mode": origin, "Captured UTC": stamp}).to_csv(args.csv, index=False)
        print(f"CSV: {args.csv.resolve()}")
