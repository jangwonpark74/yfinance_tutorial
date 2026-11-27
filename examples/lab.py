"""Small CLI shared by the labs. Examples own the Yahoo call and the analysis."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yfinance as yf
from practice_data import PROVIDER, SCENARIO, practice_frame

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


def evaluate(path, fetch, explore, *, live=False, record=False, practice=False):
    sample = ROOT / "samples" / (Path(path).stem + ".json")
    if practice:
        frame = practice_frame(int(sample.stem.split("_")[0]))
        stamp, mode = SCENARIO, PROVIDER
    elif live or record:
        yf.set_tz_cache_location(str(ROOT / ".cache" / "yfinance"))
        frame = check(fetch())
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        mode = "Live Yahoo request"
    else:
        data = json.loads(sample.read_text())
        frame = pd.DataFrame(data["rows"], columns=data["columns"])
        if data["provider"] == PROVIDER:
            stamp, mode = data["scenario"], PROVIDER
        elif data["provider"] == "Yahoo Finance via yfinance":
            stamp, mode = data["captured_utc"], "Saved Yahoo sample"
        else:
            raise ValueError(f"unrecognized sample provider in {sample.name}")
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
    mode.add_argument("--practice", action="store_true", help="generate the original synthetic classroom scenario")
    mode.add_argument("--live", action="store_true", help="fetch from Yahoo; keep the saved sample unchanged")
    mode.add_argument("--record", action="store_true", help="fetch and replace this lesson’s personal sample")
    if 112 <= int(Path(path).stem.split('_')[0]) <= 150 and (ROOT / "examples/sector_replay.py").is_file():
        mode.add_argument('--sectors', action='store_true', help='compare the same method on saved ETFs from distinct sectors')
    parser.add_argument("--csv", type=Path, help="write all result rows, source mode and capture time")
    args = parser.parse_args()
    try:
        if getattr(args, 'sectors', False):
            import sector_replay as sectors

            frame, stamp = sectors.load_panel()
            result, _ = sectors.compare(Path(path), explore, frame, stamp)
            origin = 'Saved Yahoo sector comparison'
            preview = sectors.display_rows(result)
        else:
            result, stamp, origin = evaluate(path, fetch, explore, live=args.live, record=args.record, practice=args.practice)
            preview = result.head(8)
    except Exception as exc:
        prefix = "Live data unavailable" if args.live or args.record else "Cannot replay sample"
        parser.exit(1, f"{prefix}: {exc}\nNo fallback data was substituted.\n")
    source_field = "Scenario" if origin == PROVIDER else "Captured UTC"
    label = "scenario" if origin == PROVIDER else "captured"
    print(f"{origin} | {label} {stamp} | {len(result)} result rows")
    print(preview.to_string(index=False, na_rep="—", float_format=lambda x: f"{x:,.3f}"))
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        result.assign(**{"Source mode": origin, source_field: stamp}).to_csv(args.csv, index=False)
        print(f"CSV: {args.csv.resolve()}")
