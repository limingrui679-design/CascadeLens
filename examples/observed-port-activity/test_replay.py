"""Check the site evidence against an independent integer-count calculation."""

import csv
import json
import unittest
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from figure import figure
from replay import HERE, OUT, compute, load_weeks


class PortReplay(unittest.TestCase):
    def setUp(self):
        self.lines = (HERE / "weeks.csv").read_text().splitlines()

    def test_every_comparison_from_counts(self):
        raw = defaultdict(list)
        for row in csv.DictReader(self.lines):
            raw[int(row["anchor_year"]), row["port"]].append((int(row["week"]), int(row["calls"])))
        self.assertEqual(len(raw), 24)
        data = json.loads(OUT.read_text())
        self.assertEqual(data, compute())
        self.assertEqual((HERE / "comparison.svg").read_text(), figure(data["paired"]))
        self.assertEqual(len(data["rows"]), 72)
        self.assertEqual(len(data["paired"]), 18)
        for summary in data["paired"]:
            year, horizon = summary["year"], summary["days"]
            changes = {}
            for (y, name), weeks in raw.items():
                if y != year:
                    continue
                counts = [n for _, n in sorted(weeks)]
                base = sum(counts[:8])
                current = sum(counts[8 : 8 + horizon // 7])
                changes[name] = 100 * (Fraction(56 * current, base * horizon) - 1)
            observed = changes.pop("Baltimore")
            self.assertAlmostEqual(
                summary["difference"], float(observed - sorted(changes.values())[1]), places=4
            )
            for first, second in combinations(changes, 2):
                omitted = next(p for p in changes if p not in {first, second})
                expected = observed - (changes[first] + changes[second]) / 2
                self.assertAlmostEqual(summary["omit"][omitted], float(expected), places=4)

    def test_reject_broken_calendars(self):
        broken = [self.lines[:-1], [*self.lines, self.lines[1]]]
        for col, value in ((1, "Norfolk"), (4, "2019-01-28"), (5, "-2")):
            fields = self.lines[1].split(",")
            fields[col] = value
            broken.append([self.lines[0], ",".join(fields), *self.lines[2:]])
        with TemporaryDirectory() as directory:
            path = Path(directory) / "altered.csv"
            for lines in broken:
                path.write_text("\n".join(lines))
                with self.assertRaises(ValueError):
                    load_weeks(path)

    def test_pre_event_gap_uses_only_the_reference_weeks(self):
        prior = compute()["paired"]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "zero-after.csv"
            rows = [self.lines[0]]
            for line in self.lines[1:]:
                fields = line.split(",")
                if int(fields[3]) >= 0:
                    fields[5] = "0"
                rows.append(",".join(fields))
            path.write_text("\n".join(rows))
            counterfactual = compute(path)["paired"]
        for original, changed in zip(prior, counterfactual, strict=True):
            self.assertEqual(original["prior_gap"], changed["prior_gap"])
            self.assertEqual(changed["difference"], 0)


if __name__ == "__main__":
    unittest.main()
