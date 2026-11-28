"""Audit an invented matched European call, put and forward quote."""
import argparse
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, DecimalException
import json
from pathlib import Path

MAX_AGE = timedelta(seconds=30)
MAX_SKEW = timedelta(seconds=5)


def utc(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def number(value):
    x = Decimal(value)
    if not x.is_finite():
        raise ValueError("quote and carry values must be finite")
    return x


def quote(case, key, cutoff):
    row = case[key]
    bid, ask = number(row["bid"]), number(row["ask"])
    observed, available = utc(row["observed_utc"]), utc(row["available_utc"])
    if not 0 < bid <= ask:
        raise ValueError(f"{key}: require positive, uncrossed quotes in this case")
    if not observed <= available <= cutoff:
        raise ValueError(f"{key}: quote was not usable at the cutoff")
    if cutoff - observed > MAX_AGE:
        raise ValueError(f"{key}: stale observation")
    return bid, ask, observed


def audit(case, cutoff, strike, discount):
    cb, ca, ct = quote(case, "call", cutoff)
    pb, pa, pt = quote(case, "put", cutoff)
    fb, fa, ft = quote(case, "forward", cutoff)
    if max(ct, pt, ft) - min(ct, pt, ft) > MAX_SKEW:
        raise ValueError("quote observations too far apart")
    low, high = strike + (cb - pa) / discount, strike + (ca - pb) / discount
    mid_gap = (low + high) / 2 - (fb + fa) / 2
    separation = max(Decimal(0), low - fa, fb - high)
    return low, high, fb, fa, mid_gap, separation


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("parity_cases.json"))
    args = parser.parse_args()
    try:
        tape = json.loads(args.input.read_text(encoding="utf-8"))
        cutoff = utc(tape["cutoff_utc"])
        strike, discount = number(tape["strike"]), number(tape["discount_factor"])
        if strike <= 0 or discount <= 0 or date.fromisoformat(tape["expiry"]) <= cutoff.date():
            raise ValueError("require positive strike and discount factor and a later expiry")
        print("Original synthetic teaching data")
        for case in tape["cases"]:
            name = case["name"]
            try:
                low, high, fb, fa, mid_gap, gap = audit(case, cutoff, strike, discount)
            except (KeyError, TypeError, ValueError, DecimalException) as exc:
                print(f"{name}: withheld ({exc})")
                continue
            status = "OVERLAP" if gap == 0 else "DISJOINT: investigate"
            print(f"{name}: implied [{low:.4f}, {high:.4f}], forward [{fb:.4f}, {fa:.4f}], "
                  f"midpoint gap {mid_gap:+.4f}; {status}; separation {gap:.4f}")
    except (KeyError, TypeError, ValueError, DecimalException, OSError) as exc:
        parser.exit(2, f"Parity audit withheld: {exc}\n")


if __name__ == "__main__":
    main()
