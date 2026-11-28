"""Audit a synthetic European call triple using synchronized bid/ask bands."""
import argparse
from datetime import date
from decimal import Decimal, DecimalException
from fractions import Fraction
import json
from math import lcm
from pathlib import Path

from parity_audit import MAX_SKEW, number, quote, utc

IDENTITY = ("underlying", "expiry", "settlement", "currency", "multiplier", "deliverable")


def audit(case, cutoff):
    calls = case["calls"]
    if len(calls) != 3:
        raise ValueError("need three calls")
    if any(row["kind"] != "call" or row["style"] != "European" for row in calls):
        raise ValueError("need European calls")
    identity = tuple(calls[0][key] for key in IDENTITY)
    if (not all(isinstance(value, str) and value.strip() for value in identity)
            or any(tuple(row[key] for key in IDENTITY) != identity for row in calls)):
        raise ValueError("call contract terms do not match")
    multiplier = number(calls[0]["multiplier"])
    if multiplier <= 0 or date.fromisoformat(calls[0]["expiry"]) <= cutoff.date():
        raise ValueError("need a positive multiplier and a later expiry")

    strikes = [Fraction(number(row["strike"])) for row in calls]
    if not 0 < strikes[0] < strikes[1] < strikes[2]:
        raise ValueError("need three increasing positive strikes")
    left, right = strikes[1] - strikes[0], strikes[2] - strikes[1]
    # Form the smallest integer package for this unequal-width butterfly.
    ratios = (right / (left + right), Fraction(-1), left / (left + right))
    multiple = lcm(*(weight.denominator for weight in ratios))
    weights = tuple(int(weight * multiple) for weight in ratios)

    quotes = [quote({"call": row}, "call", cutoff) for row in calls]
    times = [stamp for _, _, stamp in quotes]
    if max(times) - min(times) > MAX_SKEW:
        raise ValueError("quote observations too far apart")
    low = sum(w * (bid if w > 0 else ask) for w, (bid, ask, _) in zip(weights, quotes))
    high = sum(w * (ask if w > 0 else bid) for w, (bid, ask, _) in zip(weights, quotes))
    return weights, low, (low + high) / 2, high


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("convexity_cases.json"))
    args = parser.parse_args()
    try:
        tape = json.loads(args.input.read_text(encoding="utf-8"), parse_float=Decimal)
        cutoff = utc(tape["cutoff_utc"])
        print("Original synthetic teaching data")
        for case in tape["cases"]:
            name = case["name"]
            try:
                weights, low, mid, high = audit(case, cutoff)
            except (KeyError, TypeError, ValueError, DecimalException) as error:
                print(f"{name}: withheld ({error})")
                continue
            status = "POSSIBLE" if high >= 0 else "INCONSISTENT: investigate"
            legs = "/".join(f"{weight:+d}" for weight in weights)
            print(f"{name}: legs {legs}; midpoint {mid:+.2f}; "
                  f"band [{low:+.2f}, {high:+.2f}]; {status}")
    except (KeyError, TypeError, ValueError, DecimalException, OSError) as error:
        parser.exit(2, f"Convexity audit withheld: {error}\n")


if __name__ == "__main__":
    main()
