import unittest

from replay import choose


class CapacityTests(unittest.TestCase):
    def test_minimax_can_trade_mean_for_a_smaller_worst_gap(self):
        history = [{"a": 0.9, "b": 0.55}, {"a": 0.9, "b": 0.55}, {"a": 0, "b": 0.55}]
        self.assertEqual(
            choose(history, 1),
            {"last year": ("b",), "three-year mean": ("a",), "minimax regret": ("b",)},
        )

    def test_training_intersection_and_lexical_ties(self):
        sample = [{"x": 2.0, "y": 2.0, "z": 5.0}, {"x": 2.0, "y": 2.0}]
        self.assertEqual(set(choose(sample, 1).values()), {("x",)})
        self.assertEqual(set(choose(sample, 2).values()), {("x", "y")})
        self.assertEqual(choose(sample, 3), {})


if __name__ == "__main__":
    unittest.main()
