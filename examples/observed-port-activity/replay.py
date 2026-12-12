"""Rebuild the observed port-call comparisons from the frozen weekly series."""

import argparse
import csv
import json
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
OUT = HERE / "observed.json"
PORTS = {
    "port103": "Baltimore",
    "port815": "New York-New Jersey",
    "port826": "Norfolk",
    "port901": "Philadelphia",
}
YEARS = range(2019, 2025)
WEEKS = range(-8, 12)


def load_weeks(path):
    data = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            year, week, calls = (int(row[field]) for field in ("anchor_year", "week", "calls"))
            port = PORTS[row["portid"]]
            expected_start = date(year, 3, 26) + timedelta(weeks=week)
            key = year, port
            if row["port"] != port or year not in YEARS or week not in WEEKS:
                raise ValueError(f"Unknown port or period in {row}")
            if week in data[key] or calls < 0 or date.fromisoformat(row["start"]) != expected_start:
                raise ValueError(f"Duplicate week, invalid count or unexpected date in {row}")
            data[key][week] = calls
    for year in YEARS:
        for port in PORTS.values():
            weeks = data[year, port]
            if weeks.keys() != set(WEEKS):
                raise ValueError(f"Missing weeks for {port} in {year}")
            if not sum(weeks[w] for w in range(-8, -4)):
                raise ValueError(f"Zero reference volume for {port} in {year}")
    return data


def rate_change(before, after, before_weeks, after_weeks):
    return 100 * (after * before_weeks / (before * after_weeks) - 1)


def relative_gap(changes):
    controls = [value for port, value in changes.items() if port != "Baltimore"]
    return changes["Baltimore"] - median(controls)


def summarize(year, length, panel):
    changes = {}
    leads = {}
    rows = []
    for port in PORTS.values():
        series = panel[year, port]
        early = sum(series[w] for w in range(-8, -4))
        recent = sum(series[w] for w in range(-4, 0))
        before = early + recent
        after = sum(series[w] for w in range(length))
        changes[port] = rate_change(before, after, 8, length)
        leads[port] = rate_change(early, recent, 4, 4)
        rows.append(
            dict(
                year=year,
                days=7 * length,
                port=port,
                pre_calls=before,
                post_calls=after,
                pre_daily=round(before / 56, 3),
                post_daily=round(after / (length * 7), 3),
                change=round(changes[port], 4),
            )
        )
    controls = {port: value for port, value in changes.items() if port != "Baltimore"}
    # Recompute the median with each comparator omitted to reveal single-port leverage.
    sensitivity = {
        omitted: round(relative_gap({p: v for p, v in changes.items() if p != omitted}), 4)
        for omitted in controls
    }
    paired = dict(
        year=year,
        days=7 * length,
        baltimore=round(changes["Baltimore"], 4),
        comparison=round(median(controls.values()), 4),
        difference=round(relative_gap(changes), 4),
        prior_gap=round(relative_gap(leads), 4),
        omit=sensitivity,
    )
    return rows, paired


def compute(path=HERE / "weeks.csv"):
    panel = load_weeks(path)
    comparisons = []
    observations = []
    for year in YEARS:
        for weeks in (4, 8, 12):
            rows, paired = summarize(year, weeks, panel)
            observations.extend(rows)
            comparisons.append(paired)
    return dict(rows=observations, paired=comparisons)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    text = json.dumps(compute(), indent=2, allow_nan=False) + "\n"
    if args.check:
        if OUT.read_text() != text:
            raise SystemExit("Observed port replay differs from the site data")
    else:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text)
