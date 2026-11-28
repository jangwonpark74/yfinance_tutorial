"""Reconcile a synthetic USD portfolio and benchmark from a KRW investor's view."""

import argparse
import csv
import hashlib
import io
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

SERIES = ("portfolio_usd", "benchmark_usd", "krw_per_usd")
FIELDS = ("series", "observed_utc", "available_utc", "value")
CASE = Path(__file__).with_name("fx_case.csv")
MARKS = tuple(datetime(2025, 1, day, 21, tzinfo=timezone.utc) for day in (6, 7, 8))
ONE = Decimal(1)
ZERO = Decimal(0)


@dataclass(frozen=True)
class Quote:
    observed: datetime
    available: datetime
    value: Decimal


def utc(text):
    if not text or not text.endswith("Z"):
        raise ValueError("timestamp must be UTC with a Z suffix")
    return datetime.fromisoformat(text)


def load_quotes(path, raw=None):
    tape = {name: {} for name in SERIES}
    with io.StringIO((path.read_bytes() if raw is None else raw).decode("utf-8"), newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError(f"Expected columns: {', '.join(FIELDS)}")
        for row in reader:
            try:
                if None in row:
                    raise ValueError("extra fields")
                observed, available = utc(row["observed_utc"]), utc(row["available_utc"])
                value = Decimal(row["value"])
                quotes = tape[row["series"]]
                if not value.is_finite() or value <= ZERO or observed > available:
                    raise ValueError("invalid quote or publication time")
                if observed in quotes:
                    raise ValueError("duplicate observation timestamp; this exercise does not model revisions")
                quotes[observed] = Quote(observed, available, value)
            except (KeyError, ValueError, TypeError, InvalidOperation) as error:
                raise ValueError(f"{path.name}:{reader.line_num}: {error}") from error
    return tape


def select_quote(tape, series, mark, cutoff):
    # Price indices must be from the exact mark. Only FX can use a nearby fix.
    max_age = timedelta(minutes=15) if series == "krw_per_usd" else timedelta(0)
    allowed = (quote for quote in tape[series].values()
               if mark - max_age <= quote.observed <= mark and quote.available <= cutoff)
    selected = max(allowed, key=lambda q: q.observed, default=None)
    if selected is None:
        raise ValueError(f"{mark.isoformat()}: missing, stale or unpublished {series} quote")
    return selected


def reconcile(tape):
    rows = []
    previous = initial = None
    for mark in MARKS:
        cutoff = mark + timedelta(minutes=5)
        picks = {series: select_quote(tape, series, mark, cutoff) for series in SERIES}
        p, b, fx = (picks[name].value for name in SERIES)
        if initial is None:
            initial = (p, b, fx)
        p0, b0, f0 = initial
        cumulative_p = p * fx / (p0 * f0) - ONE
        cumulative_b = b * fx / (b0 * f0) - ONE
        row = {"source": "Original synthetic teaching data", "valuation_utc": mark.isoformat(),
               "decision_cutoff_utc": cutoff.isoformat()}
        for series, quote in picks.items():
            row[series] = quote.value
            row[f"{series}_observed_utc"] = quote.observed.isoformat()
            row[f"{series}_available_utc"] = quote.available.isoformat()
        if previous is None:
            row.update(dict.fromkeys(("portfolio_usd_return", "benchmark_usd_return", "fx_return",
                                     "portfolio_fx_interaction", "benchmark_fx_interaction",
                                     "portfolio_krw_return", "benchmark_krw_return", "active_krw_pp")))
        else:
            pp, bp, fp = previous
            rp, rb, rf = p / pp - ONE, b / bp - ONE, fx / fp - ONE
            pk, bk = p * fx / (pp * fp) - ONE, b * fx / (bp * fp) - ONE
            row.update(portfolio_usd_return=rp, benchmark_usd_return=rb, fx_return=rf,
                       portfolio_fx_interaction=rp * rf, benchmark_fx_interaction=rb * rf,
                       portfolio_krw_return=pk, benchmark_krw_return=bk, active_krw_pp=(pk - bk) * 100)
        row.update(portfolio_cumulative_krw_return=cumulative_p, benchmark_cumulative_krw_return=cumulative_b,
                   cumulative_active_krw_pp=(cumulative_p - cumulative_b) * 100)
        rows.append(row)
        previous = p, b, fx
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=CASE, help="Replay a copy of the synthetic tape")
    parser.add_argument("--csv", type=Path, help="Write the dated reconciliation ledger")
    args = parser.parse_args()
    try:
        if args.csv and args.csv.resolve() in (args.input.resolve(), CASE.resolve()):
            raise ValueError("CSV output must not overwrite an input tape")
        raw = args.input.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        rows = reconcile(load_quotes(args.input, raw))
        for row in rows:
            row["input_sha256"] = digest
            if args.input.resolve() != CASE.resolve():
                row["source"] = "Local experiment; input claims not verified"
        if args.csv:
            args.csv.parent.mkdir(parents=True, exist_ok=True)
            with args.csv.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Report withheld: {error}\n")
    print(rows[0]["source"])
    print("Valuation (UTC)        USD portfolio    FX move    KRW portfolio   KRW benchmark   Active (pp)")
    for row in rows[1:]:
        print(f"{row['valuation_utc'][:16]:22} {row['portfolio_usd_return']:>12.2%}"
              f" {row['fx_return']:>10.2%} {row['portfolio_krw_return']:>15.2%}"
              f" {row['benchmark_krw_return']:>15.2%} {row['active_krw_pp']:>13.2f}")
    print(f"Cumulative active return: {rows[-1]['cumulative_active_krw_pp']:.2f} percentage points")


if __name__ == "__main__":
    main()
