import json
import random
import unittest
from pathlib import Path

from lam import solve


class TransportationTests(unittest.TestCase):
    def test_published_examples(self):
        examples = Path(__file__).parent
        for name, lam_cost, nw_cost in [("paper_1", 410, 540), ("paper_2", 799, 975)]:
            data = json.loads((examples / (name + ".json")).read_text())
            for method, expected in [("lam", lam_cost), ("northwest", nw_cost)]:
                with self.subTest(name=name, method=method):
                    self.assertEqual(solve(**data, method=method)["total_cost"], expected)

    def test_conservation_and_cost(self):
        rng = random.Random(37)
        for _ in range(200):
            supply = [rng.randrange(8) for _ in range(rng.randint(1, 5))]
            demand = [rng.randrange(8) for _ in range(rng.randint(1, 5))]
            costs = [[rng.randrange(-2, 12) for _ in demand] for _ in supply]
            result = solve(costs, supply, demand, dummy_cost=4)
            flows = result["shipments"]
            gap = sum(supply) - sum(demand)
            target_rows = supply + ([-gap] if gap < 0 else [])
            target_cols = demand + ([gap] if gap > 0 else [])
            self.assertEqual([sum(row) for row in flows], target_rows)
            self.assertEqual([sum(col) for col in zip(*flows)], target_cols)
            self.assertTrue(all(q >= 0 for row in flows for q in row))
            total = sum(q * (costs[i][j] if i < len(supply) and j < len(demand) else 4)
                        for i, row in enumerate(flows) for j, q in enumerate(row))
            self.assertEqual(result["total_cost"], total)

    def test_zero_tie_and_invalid(self):
        self.assertEqual(solve([[1]], [0], [0])["shipments"], [[0]])
        self.assertEqual(solve([[1, 1], [1, 1]], [2, 2], [2, 2])["shipments"], [[2, 0], [0, 2]])
        with self.assertRaises(ValueError):
            solve([[1]], [-1], [1])


if __name__ == "__main__":
    unittest.main()
