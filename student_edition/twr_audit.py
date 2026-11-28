"""Reconcile exact event-boundary time-weighted return on synthetic teaching data."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal, DecimalException
from pathlib import Path

FIELDS = ["event_utc", "event", "value_before", "external_flow", "value_after"]


def audit(path):
    """Return dated subperiods, linked return, raw balance change, and investment P&L."""
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != FIELDS:
            raise ValueError("unexpected ledger columns")
        rows = list(reader)
    if len(rows) < 2:
        raise ValueError("opening and closing marks are required")

    segments = []
    linked = Decimal(1)
    net_flow = Decimal(0)
    previous_time = previous_after = opening = None
    for index, row in enumerate(rows):
        kind = "start" if index == 0 else "end" if index == len(rows) - 1 else "flow"
        line = index + 2
        if None in row or not all(row[k] for k in FIELDS) or row["event"] != kind:
            raise ValueError(f"row {line}: expected a complete {kind} record")
        timestamp = datetime.strptime(row["event_utc"], "%Y-%m-%dT%H:%M:%SZ")
        if previous_time is not None and timestamp <= previous_time:
            raise ValueError(f"row {line}: timestamps must increase strictly")
        before, flow, after = (Decimal(row[k]) for k in FIELDS[2:])
        if not all(x.is_finite() for x in (before, flow, after)):
            raise ValueError(f"row {line}: values must be finite")
        if before <= 0 or after <= 0:
            raise ValueError(f"row {line}: this case requires positive portfolio values")
        if (flow != 0) != (kind == "flow") or before + flow != after:
            raise ValueError(f"row {line}: external flow does not reconcile the two marks")
        if previous_after is None:
            opening = after
        else:
            factor = before / previous_after
            linked *= factor
            segments.append((row["event_utc"], previous_after, before, flow, after, factor))
        net_flow += flow
        previous_time, previous_after = timestamp, after
    return segments, linked - 1, after / opening - 1, after - opening - net_flow


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("twr_case.csv"))
    args = parser.parse_args()
    try:
        segments, twr, balance_change, pnl = audit(args.input)
    except (ValueError, DecimalException, OSError, csv.Error) as exc:
        parser.exit(2, f"Exact TWR withheld: {exc}\n")
    print("Original synthetic teaching data")
    print("End (UTC) | Starting value | Pre-flow value | Signed flow | Post-flow value | Factor")
    for time, start, before, flow, after, factor in segments:
        print(f"{time} | {start} | {before} | {flow:+} | {after} | {factor:.6f}")
    print(f"Time-weighted return: {twr:+.2%}")
    print(f"Raw balance change (not a performance return): {balance_change:+.2%}")
    print(f"Investment P&L excluding external flows (currency units): {pnl:+.2f}")


if __name__ == "__main__":
    main()
