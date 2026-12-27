from __future__ import annotations

import unittest
from unittest.mock import patch

from cascadelens import graph_from_csv, graph_from_json, graph_from_pandas, verify_snapshot

try:
    import pandas as pd
except ImportError:
    pd = None

CUTOFF = "2026-01-01T00:00:00Z"


class OptionalDependencyTests(unittest.TestCase):
    def test_missing_pandas_has_install_hint(self) -> None:
        with (
            patch.dict("sys.modules", {"pandas": None}),
            self.assertRaisesRegex(ImportError, r"cascadelens\[pandas\]"),
        ):
            graph_from_pandas(None)


@unittest.skipIf(pd is None, "requires the pandas extra")
class PandasTests(unittest.TestCase):
    def test_typed_tables_match_json(self) -> None:
        first = 2**53 + 1
        nodes = pd.DataFrame(
            {
                "id": pd.Series([first, first + 1], dtype="Int64"),
                "label": pd.Categorical(["Source", "Plant"]),
                "online": pd.Series([True, False], dtype="boolean"),
                "criticality": [0.0, 1.0],
            }
        )
        edges = pd.DataFrame({"source": [first], "target": [first + 1], "weight": [0.5]})
        graph = graph_from_pandas(edges, nodes, decision_cutoff=CUTOFF)
        expected = graph_from_json(
            {
                "nodes": [
                    {"id": first, "label": "Source", "online": True, "criticality": 0.0},
                    {"id": first + 1, "label": "Plant", "online": False, "criticality": 1.0},
                ],
                "edges": [{"source": first, "target": first + 1, "weight": 0.5}],
            },
            decision_cutoff=CUTOFF,
        )
        for key in ("nodes", "edges"):
            self.assertEqual(expected[key], graph[key])
        self.assertEqual([], verify_snapshot(graph))
        self.assertEqual("user_provided", graph["sources"][0]["license"]["mode"])
        self.assertEqual(graph, graph_from_pandas(edges, nodes, decision_cutoff=CUTOFF))

    def test_inferred_nodes_and_parallel_edges_match_csv(self) -> None:
        edges = pd.DataFrame(
            {"source": ["A", "A"], "target": ["B", "B"], "weight": [0.0, 1.0]},
            index=[42, 42],
        )
        graph = graph_from_pandas(edges, decision_cutoff=CUTOFF)
        csv = graph_from_csv("source,target,weight\nA,B,0\nA,B,1\n", decision_cutoff=CUTOFF)
        for key in ("nodes", "edges"):
            self.assertEqual(csv[key], graph[key])
            for item in graph[key]:
                self.assertEqual("MODEL_INFERRED", item["evidence"]["grade"])
        for edge in graph["edges"]:
            self.assertFalse(edge["properties"]["eligibleForPrimaryEstimate"])

    def test_identical_rows_keep_distinct_ids_and_category_values(self) -> None:
        edges = pd.DataFrame(
            {
                "source": pd.Categorical(["A", "A"]),
                "target": pd.Categorical(["B", "B"]),
                "source_label": pd.Categorical(["Origin", "Origin"]),
                "target_label": [0, 0],
            }
        )
        original = edges.copy(deep=True)
        graph = graph_from_pandas(edges, decision_cutoff=CUTOFF)
        self.assertEqual(["Origin", "0"], [node["label"] for node in graph["nodes"]])
        self.assertEqual(2, len({edge["id"] for edge in graph["edges"]}))
        self.assertEqual([], verify_snapshot(graph))
        pd.testing.assert_frame_equal(original, edges)

    def test_empty_edge_table_needs_explicit_nodes(self) -> None:
        edges = pd.DataFrame(columns=["source", "target"])
        with self.assertRaisesRegex(ValueError, "no nodes"):
            graph_from_pandas(edges)
        graph = graph_from_pandas(edges, pd.DataFrame({"id": ["A"]}))
        self.assertEqual(1, len(graph["nodes"]))
        self.assertEqual([], graph["edges"])

    def test_invalid_tables(self) -> None:
        edges = pd.DataFrame({"source": ["A"], "target": ["B"]})
        with self.assertRaisesRegex(TypeError, "DataFrame"):
            graph_from_pandas([{"source": "A", "target": "B"}])
        for frame in (
            pd.DataFrame({"target": ["A"]}),
            pd.DataFrame([["A", "B", "B"]], columns=["source", "target", "target"]),
            pd.DataFrame([["A", "B", 0]], columns=["source", "target", 1]),
            edges.assign(source="  "),
            edges.assign(weight=1.01),
            edges.assign(weight=0.3, lower=0.4),
            edges.assign(weight=0.5, upper=0.4),
            edges.assign(lower=-0.1),
            edges.assign(unknown=[[1, 2]]),
        ):
            with self.subTest(frame=frame), self.assertRaises(ValueError):
                graph_from_pandas(frame)
        for ids in (["A"], ["A", "B", "A"], ["A", "B", None]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                graph_from_pandas(edges, pd.DataFrame({"id": ids}))
        with self.assertRaisesRegex(ValueError, "duplicate node id"):
            graph_from_pandas(edges, pd.DataFrame({"id": ["A", "B", 1, "1"]}))
        with self.assertRaisesRegex(ValueError, "missing required column 'id'"):
            graph_from_pandas(edges, pd.DataFrame({"name": ["A", "B"]}))
        with self.assertRaisesRegex(ValueError, "criticality"):
            graph_from_pandas(edges, pd.DataFrame({"id": ["A", "B"], "criticality": [0, pd.NA]}))

    def test_missing_and_nonfinite_cells_are_rejected(self) -> None:
        edges = pd.DataFrame({"source": ["A"], "target": ["B"]})
        for value in (None, pd.NA, pd.NaT, float("nan"), float("inf"), float("-inf")):
            for field in ("source", "weight", "custom"):
                with (
                    self.subTest(field=field, value=value),
                    self.assertRaisesRegex(ValueError, field),
                ):
                    graph_from_pandas(edges.assign(**{field: [value]}))

    def test_import_limits(self) -> None:
        edges = pd.DataFrame({"source": ["A"], "target": ["B"]})
        for limit in ("MAX_NODES", "MAX_EDGES", "MAX_GRAPH_BYTES"):
            with (
                self.subTest(limit=limit),
                patch(f"cascadelens.imports.{limit}", 0),
                self.assertRaises(ValueError),
            ):
                graph_from_pandas(edges)
