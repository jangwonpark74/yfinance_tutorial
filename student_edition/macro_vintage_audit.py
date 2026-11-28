"""Replay a fictional GDP/core-CPI regime using only available release vintages."""
import argparse
from datetime import date
from decimal import Decimal, DecimalException
import json
from pathlib import Path
from typing import NamedTuple

from parity_audit import utc


class Vintage(NamedTuple):
    period: date
    available: str
    level: Decimal


def vintages(rows):
    series = {"GDP": {}, "CPI": {}}
    seen = set()
    for row in rows:
        name = row["series"]
        period = date.fromisoformat(row["period"])
        stamp = utc(row["available_utc"])
        level = Decimal(row["level"])
        if name not in series or period.isoformat() != row["period"] or period.day != 1:
            raise ValueError("expected GDP or CPI with a period-start date")
        if name == "GDP" and period.month not in (1, 4, 7, 10):
            raise ValueError("GDP requires a calendar-quarter start")
        if not level.is_finite() or level <= 0:
            raise ValueError("each level must be positive and finite")
        key = name, period, stamp
        if key in seen:
            raise ValueError("duplicate series, period and availability")
        seen.add(key)
        tape = series[name].setdefault(period, [])
        tape.append(Vintage(period, row["available_utc"], level))
    return series


def latest(versions, cutoff):
    eligible = (v for v in versions if cutoff is None or utc(v.available) <= cutoff)
    return max(eligible, default=None, key=lambda v: utc(v.available))


def comparable(periods, cutoff):
    released = [v for versions in periods.values() if (v := latest(versions, cutoff))]
    if not released:
        raise ValueError("no observation was available at cutoff")
    current = max(released, key=lambda v: v.period)
    prior_period = current.period.replace(year=current.period.year - 1)
    prior = latest(periods.get(prior_period, ()), cutoff)
    if prior is None:
        raise ValueError(f"missing exact year-earlier period {prior_period}")
    return current, prior


def phase(gdp, cpi):
    fast = gdp[0].level > gdp[1].level * Decimal("1.025")
    hot = cpi[0].level > cpi[1].level * Decimal("1.030")
    return { (True, True): "Overheat", (False, True): "Stagflation",
             (True, False): "Recovery", (False, False): "Reflection" }[fast, hot]


def describe(label, values):
    now, prior = values
    rate = 100 * (now.level / prior.level - 1)
    return (f"{label} {rate:.2f}%: {now.period} available {now.available}; "
            f"base {prior.period} available {prior.available}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("macro_vintages.json"))
    args = parser.parse_args()
    try:
        tape = json.loads(args.input.read_text(encoding="utf-8"), parse_float=Decimal)
        series = vintages(tape["releases"])
        print("Original synthetic teaching data")
        for text in tape["cutoffs_utc"]:
            cutoff = utc(text)
            try:
                gdp = comparable(series["GDP"], cutoff)
                cpi = comparable(series["CPI"], cutoff)
            except ValueError as error:
                print(f"{text} | Withheld: {error}")
                continue
            print(f"{text} | As known: {phase(gdp, cpi)}")
            print(describe("GDP", gdp))
            print(describe("CPI", cpi))
            # Deliberately allow future revisions, never a different reference period.
            revised_gdp = tuple(latest(series["GDP"][v.period], None) for v in gdp)
            revised_cpi = tuple(latest(series["CPI"][v.period], None) for v in cpi)
            print(f"{text} | Latest vintage on the same dates (not a signal): {phase(revised_gdp, revised_cpi)}")
    except (KeyError, TypeError, ValueError, OSError, DecimalException) as error:
        parser.exit(2, f"Cannot audit the macro tape: {error}\n")


if __name__ == "__main__":
    main()
