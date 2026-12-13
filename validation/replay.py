"""Freeze a pre-period mixture, then separate the three post-event windows."""

import csv
from datetime import date, timedelta
from itertools import product
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
PORTS = ("Baltimore", "New York-New Jersey", "Norfolk", "Philadelphia")


def fit(series, peers):
    # Each input series is already indexed to its own six-week mean.
    if any(len(series[i]) != 6 for i in (0, *peers)):
        raise ValueError("Fit must stop before the two check weeks")

    def loss(w):
        residuals = [
            series[0][t] - sum(a * series[j][t] for a, j in zip(w, peers, strict=True))
            for t in range(6)
        ]
        return mean(x * x for x in residuals) + 0.01 * sum((a - 1 / len(peers)) ** 2 for a in w)

    grid = [
        tuple(v / 20 for v in (*prefix, 20 - sum(prefix)))
        for prefix in product(range(21), repeat=len(peers) - 1)
        if sum(prefix) <= 20
    ]
    return min(grid, key=lambda w: (loss(w), w))


def audit(data):
    scales = [mean(s[:6]) for s in data]
    if min(scales) <= 0:
        raise ValueError("Empty reference window")
    z = [[v / c for v in s] for s, c in zip(data, scales, strict=True)]
    pre = [s[:6] for s in z]
    fits = []
    for omit in range(4):
        peers = [i for i in [1, 2, 3] if i != omit]
        w = fit(pre, peers)
        fits.append([dict(zip(peers, w, strict=True)).get(i, 0) for i in range(1, 4)])
    out = []
    for start, end in ((6, 8), (8, 12), (12, 16), (16, 20)):
        obs, *donors = [mean(s[start:end]) for s in z]
        differences = [
            100 * (obs - sum(a * b for a, b in zip(w, donors, strict=True))) for w in fits
        ]
        values = [100 * (obs - 1), 100 * (obs - median(donors)), *differences]
        out.append([round(x, 5) for x in values])
    return {"weights": fits, "gaps": out}


def compute():
    source = HERE.parent / "examples/observed-port-activity/weeks.csv"
    index = {}
    with source.open() as f:
        for row in csv.DictReader(f):
            yr, p, w = int(row["anchor_year"]), row["port"], int(row["week"])
            key = (yr, p, w)
            assert key not in index and date.fromisoformat(row["start"]) == date(
                yr, 3, 26
            ) + timedelta(weeks=w)
            index[key] = int(row["calls"])
    assert len(index) == 480 and min(index.values()) >= 0
    rows = []
    for yr in range(2019, 2025):
        vals = [[index[yr, p, w] for w in range(-8, 12)] for p in PORTS]
        x = audit(vals)
        perturbed = audit([s[:6] + [0] * 14 for s in vals])
        assert x["weights"] == perturbed["weights"]
        assert all(abs(sum(w) - 1) < 1e-10 and min(w) >= 0 for w in x["weights"])
        rows.append({"year": yr, **x})
    return {
        "rows": rows,
        "donors": list(PORTS[1:]),
        "methods": ["Own history", "Median", "Fitted"] + ["Omit " + p for p in PORTS[1:]],
        "periods": ["Pre-check", "Days 1-28", "Days 29-56", "Days 57-84"],
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with the committed result")
    args = parser.parse_args()
    out = HERE / "results.json"
    result = json.dumps(compute(), indent=2, allow_nan=False, sort_keys=True) + "\n"
    if args.check:
        if out.read_text() != result:
            raise SystemExit("Results differ from the committed replay")
        print("Reproduced", out.name)
    else:
        out.write_text(result)
