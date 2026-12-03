"""Small CLI shared by the labs. Examples own acquisition and analysis."""

import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from math import isfinite
from numbers import Real
from pathlib import Path

import pandas as pd
import yfinance as yf
from practice_data import PROVIDER, SCENARIO, practice_frame

ROOT = Path(__file__).resolve().parents[1]
YAHOO = "Yahoo Finance via yfinance"
KRED_NAVER = "KRED (KRVKOSPI) + Naver Finance (KPI200)"
KRED_YAHOO = "KRED (KRVKOSPI) + Yahoo Finance via yfinance (^VIX)"
SOURCE_LABEL = {YAHOO: "Yahoo", KRED_NAVER: "KRED + Naver", KRED_YAHOO: "KRED + Yahoo"}


def check(frame) -> pd.DataFrame:
    if not isinstance(frame, pd.DataFrame) or frame.dropna(how="all").empty:
        raise ValueError(
            "no rows available; check the endpoint, instrument and date range"
        )
    return frame


def dated(frame):
    """Copy an exchange-local daily index to an ISO date column (not UTC dates)."""
    frame = check(frame).copy()
    frame.index = pd.DatetimeIndex(frame.index).strftime("%Y-%m-%d")
    return frame.rename_axis("Date").reset_index()


def valid_session_dates(labels):
    """A real calendar date, spelled exactly YYYY-MM-DD; not a holiday-calendar test."""
    parsed = pd.to_datetime(labels, format="%Y-%m-%d", errors="coerce")
    return (
        parsed.notna()
        & labels.map(lambda value: isinstance(value, str))
        & labels.eq(parsed.dt.strftime("%Y-%m-%d"))
    )


def daily_panel(frame):
    """One row per observed ISO session date, ordered before shifts or date comparisons."""
    labels = frame["Date"]
    if frame.empty or not labels.is_unique or not valid_session_dates(labels).all():
        raise ValueError(
            "need unique observed session dates as real ISO YYYY-MM-DD labels"
        )
    return frame.set_index("Date").sort_index()


def require_session_schedule(frame, expected_sessions):
    """Require an exact match to a caller-supplied calendar for the entire input."""
    observed = daily_panel(frame).index
    expected = daily_panel(pd.DataFrame({"Date": expected_sessions})).index
    missing = expected.difference(observed)
    unexpected = observed.difference(expected)
    if len(missing) or len(unexpected):
        details = []
        for label, dates in (("missing", missing), ("unexpected", unexpected)):
            if len(dates):
                details.append(f"{len(dates)} {label}: {', '.join(dates[:3])}")
        raise ValueError(
            "bar dates do not match supplied session schedule ("
            + "; ".join(details)
            + ")"
        )


def usable_prices(prices):
    """For these stock, ETF and FX series, retain the grid but exclude unusable levels."""
    return prices.where(prices.gt(0) & prices.lt(float("inf")))


def whole_counts(counts):
    """Keep observed counts, including zero. Missing or impossible counts are not zeroes."""

    def observed(n):
        if isinstance(n, Real) and not isinstance(n, bool):
            value = float(n)
            if value.is_integer() and value >= 0:
                return n
        return float("nan")

    return counts.map(observed)


def exchange_times(values, zone, *, match_session=False):
    """Convert aware observations to one exchange clock; don't guess an offset for a naive time."""

    def instant(value):
        if pd.isna(value):
            return pd.NaT
        stamp = pd.Timestamp(value)
        if pd.isna(stamp) or stamp.tzinfo is None:
            raise ValueError("timestamp needs an explicit UTC offset")
        return stamp.tz_convert("UTC")

    local = pd.to_datetime(values.map(instant), utc=True).dt.tz_convert(zone)
    if (
        match_session
        and (
            local.notna() & local.dt.strftime("%Y-%m-%d").ne(values.index.to_series())
        ).any()
    ):
        raise ValueError(f"timestamp does not belong to the labelled {zone} session")
    return local


def unpack_sample(raw, lesson, provider):
    """Read the labelled input, not a transcript. Keep null cells; never pad ragged rows."""

    def unique_fields(pairs):
        fields = dict(pairs)
        if len(fields) != len(pairs):
            raise ValueError(
                "duplicate JSON field; each sample field must occur only once"
            )
        return fields

    def finite_number(text):
        number = float(text)
        if not isfinite(number):
            raise ValueError(
                f"nonfinite JSON number {text}; use null for a missing observation"
            )
        return number

    data = json.loads(
        raw,
        object_pairs_hook=unique_fields,
        parse_constant=finite_number,
        parse_float=finite_number,
    )
    if not isinstance(data, dict) or data.get("lesson") != lesson:
        raise ValueError(
            f"expected a sample for lesson {lesson}; check the JSON lesson field"
        )
    if data.get("provider") == PROVIDER:
        stamp, mode = data.get("scenario"), PROVIDER
        if not isinstance(stamp, str) or not stamp.strip() or "captured_utc" in data:
            raise ValueError(
                "synthetic input needs a scenario label, not a capture timestamp"
            )
    elif data.get("provider") == provider and provider in SOURCE_LABEL:
        stamp, mode = data.get("captured_utc"), f"Saved {SOURCE_LABEL[provider]} sample"
        try:
            offset = (
                datetime.fromisoformat(stamp).utcoffset()
                if isinstance(stamp, str)
                else None
            )
        except ValueError:
            offset = None
        if offset != timedelta(0) or "scenario" in data:
            raise ValueError(
                "historical input needs an explicit UTC capture timestamp, not a scenario"
            )
    else:
        raise ValueError(
            f"unrecognized sample provider for {lesson}: {data.get('provider')}"
        )
    columns, rows = data.get("columns"), data.get("rows")
    if (
        not isinstance(columns, list)
        or not columns
        or not all(isinstance(c, str) and c.strip() for c in columns)
        or len(set(columns)) != len(columns)
    ):
        raise ValueError("sample columns must have unique nonempty names")
    if not isinstance(rows, list):
        raise ValueError("sample rows must be a list")
    for i, row in enumerate(rows, 1):
        if not isinstance(row, list) or len(row) != len(columns):
            raise ValueError(
                f"sample row {i} must have one cell per column; use JSON null for a missing value"
            )
        for col, value in zip(columns, row):
            # These normalized course tables use text, numbers or null. In Python True is also 1.
            if isinstance(value, (bool, list, dict)):
                raise ValueError(
                    f"sample row {i}, column {col!r}: expected a number, text or null"
                )
    return check(pd.DataFrame(rows, columns=columns)), stamp, mode


def evaluate(
    path, fetch, explore, *, live=False, record=False, practice=False, provider=YAHOO
):
    if sum((live, record, practice)) > 1:
        raise ValueError("choose only one input mode")
    sample = ROOT / "samples" / (Path(path).stem + ".json")
    if practice:
        frame = practice_frame(int(sample.stem.split("_")[0]))
        stamp, mode = SCENARIO, PROVIDER
    elif live or record:
        if provider in (YAHOO, KRED_YAHOO):
            yf.set_tz_cache_location(str(ROOT / ".cache" / "yfinance"))
        frame = check(fetch())
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        mode = f"Live {SOURCE_LABEL[provider]} request"
    else:
        frame, stamp, mode = unpack_sample(sample.read_bytes(), sample.stem, provider)
    encoded = None
    if record:
        payload = {
            "captured_utc": stamp,
            "provider": provider,
            "lesson": sample.stem,
            "columns": list(frame.columns),
            "rows": json.loads(frame.to_json(orient="values", double_precision=15)),
        }
        if provider in (YAHOO, KRED_YAHOO):
            payload["yfinance_version"] = yf.__version__
        encoded = json.dumps(payload, indent=2, allow_nan=False) + "\n"
        # Calculate on the bytes that a future offline replay would actually use.
        frame, _, _ = unpack_sample(encoded, sample.stem, provider)
    result = check(explore(frame.copy()))
    if encoded is not None:
        sample.parent.mkdir(exist_ok=True)
        tmp = sample.with_suffix(".json.tmp")
        tmp.write_text(encoded, encoding="utf-8")
        tmp.replace(sample)
    return result, stamp, mode


def run(path, fetch, explore, *, provider=YAHOO, event_report=None):
    parser = argparse.ArgumentParser(
        description="Replay the saved sample unless live access is requested."
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--input",
        type=Path,
        metavar="JSON",
        help="replay your own copy of this lab’s input as a local experiment",
    )
    mode.add_argument(
        "--practice",
        action="store_true",
        help="generate the original synthetic classroom scenario",
    )
    mode.add_argument(
        "--live",
        action="store_true",
        help=f"fetch from {SOURCE_LABEL[provider]}; keep the saved sample unchanged",
    )
    mode.add_argument(
        "--record",
        action="store_true",
        help="fetch and replace this lesson’s personal sample",
    )
    if (
        112 <= int(Path(path).stem.split("_")[0]) <= 150
        and (ROOT / "examples/sector_replay.py").is_file()
    ):
        mode.add_argument(
            "--sectors",
            action="store_true",
            help="compare the same method on saved ETFs from distinct sectors",
        )
    parser.add_argument(
        "--csv", type=Path, help="write all result rows and their source information"
    )
    args = parser.parse_args()
    if args.csv:
        dest = args.csv.resolve()
        if dest.is_relative_to((ROOT / "samples").resolve()) or (
            args.input
            and args.input.is_file()
            and dest.exists()
            and dest.samefile(args.input)
        ):
            parser.error(
                "--csv must not overwrite a sample or the experiment input; choose another path"
            )
    metadata = {}
    preview = None
    try:
        if args.input:
            raw = args.input.read_bytes()
            frame, stamp, parent = unpack_sample(raw, Path(path).stem, provider)
            result = check(explore(frame))
            origin = "Local experiment"
            metadata = {
                "Parent source": parent,
                (
                    "Parent scenario" if parent == PROVIDER else "Parent capture UTC"
                ): stamp,
                "Input SHA-256": hashlib.sha256(raw).hexdigest(),
            }
        elif getattr(args, "sectors", False):
            import sector_replay as sectors

            frame, stamp = sectors.load_panel()
            result, _ = sectors.compare(Path(path), explore, frame, stamp)
            origin = "Saved Yahoo sector comparison"
            preview = sectors.display_rows(result)
        else:
            result, stamp, origin = evaluate(
                path,
                fetch,
                explore,
                live=args.live,
                record=args.record,
                practice=args.practice,
                provider=provider,
            )
    except Exception as exc:
        prefix = (
            "Live data unavailable"
            if args.live or args.record
            else "Cannot replay sample"
        )
        parser.exit(1, f"{prefix}: {exc}\nNo fallback data was substituted.\n")
    if args.input:
        label = " | ".join(f"{key}: {value}" for key, value in metadata.items())
    else:
        metadata = {"Scenario" if origin == PROVIDER else "Captured UTC": stamp}
        label = f"{'scenario' if origin == PROVIDER else 'captured'} {stamp}"
    print(f"{origin} | {label} | {len(result)} result rows")
    if preview is None:
        if event_report is None:
            preview = result.head(8)
        else:
            counts, preview = event_report(result)
            print(" | ".join(f"{name}: {count:,}" for name, count in counts.items()))
    if not preview.empty:
        with pd.option_context("display.float_format", "{:,.3f}".format):
            print(preview.to_string(index=False, na_rep="—"))
    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        result.assign(**{"Source mode": origin, **metadata}).to_csv(
            args.csv, index=False
        )
        print(f"CSV: {args.csv.resolve()}")
