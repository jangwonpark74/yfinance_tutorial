"""Replay a synthetic annual revenue fact as it was available at a decision."""
import argparse
import csv
from datetime import date, datetime, timezone
from decimal import Decimal, DecimalException
from pathlib import Path

FIELDS = ["fiscal_end", "filing_id", "accepted_utc", "available_utc", "revenue"]
PERIODS = (date(2023, 12, 31), date(2024, 12, 31))
CUTOFFS = (
    "2025-02-14T14:02:59Z", "2025-02-14T14:03:00Z",
    "2025-03-03T16:05:59Z", "2025-03-03T16:06:00Z",
)


def utc(stamp):
    return datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def load_tape(path):
    with path.open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != FIELDS:
            raise ValueError("unexpected filing tape columns")
        tape = []
        seen = set()
        for row in reader:
            if None in row or not all(row.values()):
                raise ValueError("incomplete filing row")
            period = date.fromisoformat(row["fiscal_end"])
            accepted, available = utc(row["accepted_utc"]), utc(row["available_utc"])
            revenue = Decimal(row["revenue"])
            filing = row["filing_id"]
            key = (period, filing)
            if not revenue.is_finite() or revenue < 0 or not period < accepted.date() or accepted > available:
                raise ValueError(f"invalid filing record: {filing}")
            if key in seen:
                raise ValueError(f"duplicate filing: {filing}")
            seen.add(key)
            tape.append((period, accepted, available, filing, revenue))
    return tape


def select(tape, period, cutoff):
    eligible = [row for row in tape if row[0] == period and row[2] <= cutoff]
    if not eligible:
        return None
    latest = max(row[1] for row in eligible)
    matching = [row for row in eligible if row[1] == latest]
    if len(matching) != 1:
        raise ValueError(f"ambiguous latest eligible filings for {period.isoformat()}")
    return matching[0]


def audit(tape, cutoff):
    prior, current = [select(tape, period, cutoff) for period in PERIODS]
    growth = None
    if prior is not None and current is not None and prior[-1] > 0:
        growth = current[-1] / prior[-1] - 1
    return prior, current, growth


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("revenue_vintages.csv"))
    args = parser.parse_args()
    try:
        tape = load_tape(args.input)
        rows = [(stamp, *audit(tape, utc(stamp))) for stamp in CUTOFFS]
    except (ValueError, DecimalException, OSError, csv.Error) as exc:
        parser.exit(2, f"Vintage audit withheld: {exc}\n")
    print("Original synthetic teaching data")
    print("Decision UTC | Prior filing | Current filing | Revenue growth")
    for stamp, prior, current, growth in rows:
        old = prior[3] if prior else "Unavailable"
        new = current[3] if current else "Unavailable"
        result = f"{growth:+.2%}" if growth is not None else "Unavailable"
        print(f"{stamp} | {old} | {new} | {result}")


if __name__ == "__main__":
    main()
