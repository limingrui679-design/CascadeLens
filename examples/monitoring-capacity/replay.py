"""Replay limited industry-input monitoring using the archived BEA annual sheets."""

import csv
import hashlib
import io
import json
from itertools import combinations
from pathlib import Path
from statistics import mean, median

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "content/snapshots/bea-2023-direct-requirements"
POLICIES = ("last year", "three-year mean", "minimax regret")


def load_coefficients():
    raw = (SOURCE / "partition-000001.payload").read_bytes()
    manifest = json.loads((SOURCE / "partition-000001.manifest.json").read_text())
    if hashlib.sha256(raw).hexdigest() != manifest["sha256"]:
        raise ValueError("BEA source checksum mismatch")
    annual = {}
    book = load_workbook(io.BytesIO(raw), read_only=True, data_only=True)
    try:
        for sheet in book:
            if not sheet.title.isdigit():
                continue
            rows = list(sheet.values)
            columns = {j: str(x) for j, x in enumerate(rows[5]) if j >= 2 and x is not None}
            sectors = set(columns.values())
            panel = {industry: {} for industry in sectors}
            for row in rows[7:]:
                commodity = str(row[0])
                if commodity in sectors:
                    for j, industry in columns.items():
                        if industry != commodity and isinstance(row[j], (int, float)):
                            panel[industry][commodity] = float(row[j])
            annual[int(sheet.title)] = panel
    finally:
        book.close()
    return annual


def choose(history, k):
    """Choose portfolios strictly from the common training-period sectors."""
    sectors = sorted(set.intersection(*(set(row) for row in history)))
    if len(sectors) < k:
        return {}
    baskets = list(combinations(sectors, k))
    scores = [[sum(year[s] for s in basket) for basket in baskets] for year in history]
    best = [max(year) for year in scores]
    winners = (
        max(range(len(baskets)), key=lambda i: scores[-1][i]),
        max(range(len(baskets)), key=lambda i: sum(year[i] for year in scores)),
        min(
            range(len(baskets)),
            key=lambda i: max(b - year[i] for b, year in zip(best, scores, strict=True)),
        ),
    )
    return {policy: baskets[i] for policy, i in zip(POLICIES, winners, strict=True)}


def replay(panel):
    outcomes = []
    for year, current in sorted(panel.items()):
        if any(t not in panel for t in range(year - 3, year)):
            continue
        for industry in sorted(current):
            history = [panel[t].get(industry, {}) for t in range(year - 3, year)]
            observed = current[industry]
            for k in (1, 2, 3):
                chosen = choose(history, k)
                total = sum(observed.values())
                if (
                    total <= 0
                    or not chosen
                    or any(set(b) - observed.keys() for b in chosen.values())
                ):
                    continue
                optimal = sum(sorted(observed.values(), reverse=True)[:k])
                for policy, basket in chosen.items():
                    captured = sum(observed[s] for s in basket)
                    outcomes.append(
                        dict(
                            year=year,
                            industry=industry,
                            slots=k,
                            rule=policy,
                            basket="|".join(basket),
                            captured_share=captured / total,
                            gap_per_dollar=max(0, optimal - captured),
                        )
                    )
    return outcomes


def csv_text(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(
        {k: round(v, 12) if isinstance(v, float) else v for k, v in row.items()} for row in rows
    )
    return stream.getvalue()


def summarize(rows):
    result = []
    for k in (1, 2, 3):
        for policy in POLICIES:
            sample = [row for row in rows if row["slots"] == k and row["rule"] == policy]
            result.append(
                dict(
                    slots=k,
                    rule=policy,
                    observations=len(sample),
                    mean_captured_share=mean(r["captured_share"] for r in sample),
                    mean_gap_per_dollar=mean(r["gap_per_dollar"] for r in sample),
                    median_gap_per_dollar=median(r["gap_per_dollar"] for r in sample),
                )
            )
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    observed = replay(load_coefficients())
    for name, rows in (("replay.csv", observed), ("summary.csv", summarize(observed))):
        output = HERE / name
        value = csv_text(rows)
        if args.check:
            if output.read_text() != value:
                raise SystemExit(f"Rebuild mismatch for {name}")
        else:
            output.write_text(value)
