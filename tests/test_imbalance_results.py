import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from reproduce_imbalance import compute


class ImbalanceResultTests(unittest.TestCase):
    def test_published_counts_are_reconstructed(self):
        results = compute()
        self.assertEqual(
            (results["include"]["rising"], results["include"]["qualifying"]),
            (107, 65),
        )
        self.assertEqual(
            (
                results["include"]["decreasing"],
                results["include"]["stable"],
                results["include"]["positive_subproportional"],
            ),
            (10, 12, 43),
        )
        self.assertEqual(
            (results["exclude"]["rising"], results["exclude"]["qualifying"]),
            (110, 69),
        )
        self.assertEqual(
            (
                results["exclude"]["decreasing"],
                results["exclude"]["stable"],
                results["exclude"]["positive_subproportional"],
            ),
            (14, 11, 44),
        )

    def test_qualifying_categories_are_disjoint_and_other_rising_are_reported(self):
        results = compute()
        for row in results.values():
            self.assertEqual(
                row["qualifying"],
                row["decreasing"] + row["stable"] + row["positive_subproportional"],
            )
            self.assertEqual(
                row["rising"],
                row["qualifying"] + row["other_rising"],
            )
            self.assertEqual(row["all_transitions"], 188)


if __name__ == "__main__":
    unittest.main()
