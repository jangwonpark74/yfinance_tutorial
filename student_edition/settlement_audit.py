"""Reconcile same-day AM and PM cash-settled option proceeds."""
import argparse
from datetime import date, datetime, timezone
from decimal import Decimal, DecimalException
import json
from pathlib import Path

RULES = {"AM opening SOQ", "PM official close"}


def utc(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def positive(value):
    x = Decimal(value)
    if not x.is_finite() or x <= 0:
        raise ValueError("strike, multiplier and index levels must be positive and finite")
    return x


def settlement_key(row):
    underlying, root, rule = (row[k] for k in ("underlying", "root", "rule"))
    if not all(isinstance(v, str) and v for v in (underlying, root)) or rule not in RULES:
        raise ValueError("require underlying, contract root and recognized settlement rule")
    return underlying, root, date.fromisoformat(row["expiry"]), rule


def audit(tape):
    contracts, seen = [], set()
    for row in tape["contracts"]:
        key = settlement_key(row)
        strike, multiplier = positive(row["strike"]), positive(row["multiplier"])
        right = row["right"]
        identity = (*key, strike, right)
        if right not in {"call", "put"} or identity in seen:
            raise ValueError("unrecognized option right or duplicate contract")
        seen.add(identity)
        contracts.append((key, strike, right, multiplier))

    marks = {}
    for row in tape["marks"]:
        if row["kind"] == "screen proxy":
            continue
        if row["kind"] != "official":
            raise ValueError("unrecognized settlement mark kind")
        key = settlement_key(row)
        observed = utc(row["available_utc"])
        if observed.date() < key[2]:
            raise ValueError("official settlement cannot be available before expiry")
        marks.setdefault(key, []).append((observed, positive(row["level"])))

    lines = []
    for stamp in tape["cutoffs_utc"]:
        cutoff = utc(stamp)
        for key, strike, right, multiplier in contracts:
            eligible = [level for available, level in marks.get(key, ()) if available <= cutoff]
            if len(eligible) != 1:
                status = "Pending official mark" if not eligible else "Ambiguous official marks"
                lines.append((stamp, key[1], key[3], status, "Unavailable"))
                continue
            level = eligible[0]
            intrinsic = level - strike if right == "call" else strike - level
            proceeds = max(0, intrinsic) * multiplier
            lines.append((stamp, key[1], key[3], f"{level:.2f}", f"USD {proceeds:.2f}"))
    return lines


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("settlement_cases.json"))
    args = parser.parse_args()
    try:
        lines = audit(json.loads(args.input.read_text(encoding="utf-8")))
    except (KeyError, TypeError, ValueError, DecimalException, OSError) as exc:
        parser.exit(2, f"Settlement audit withheld: {exc}\n")
    print("Original synthetic teaching data")
    print("Cutoff UTC | Root | Settlement rule | Official level | Gross proceeds per contract")
    for row in lines:
        print(" | ".join(row))


if __name__ == "__main__":
    main()
