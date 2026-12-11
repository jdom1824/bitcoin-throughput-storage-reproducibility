import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from repro_lib import POLICIES, VIEWS, close, load_classes, load_monthly, rates


class AccountingIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.monthly, cls.periods = load_monthly()
        cls.classes = load_classes(cls.monthly, cls.periods)

    def test_coverage_is_189_complete_months_and_188_transitions(self):
        self.assertEqual(len(self.periods), 189)
        self.assertEqual(len(self.periods) - 1, 188)

    def test_monthly_rate_identity_for_both_coinbase_views(self):
        for period in self.periods:
            for view in VIEWS:
                row = self.monthly[(period, view)]
                lambda_rate, omega_rate, alpha = rates(row)
                self.assertTrue(close(omega_rate, alpha * lambda_rate, tolerance=1e-10))

    def test_class_counts_outputs_and_serialized_bytes_reconcile(self):
        for period in self.periods:
            for view in VIEWS:
                row = self.monthly[(period, view)]
                for policy in POLICIES:
                    categories = self.classes[(period, view, policy)]
                    self.assertEqual(sum(item["N"] for item in categories.values()), row["N"])
                    self.assertEqual(sum(item["O"] for item in categories.values()), row["O"])
                    self.assertEqual(sum(item["Q"] for item in categories.values()), row["Q"])
                    class_alpha = sum(item["Q"] for item in categories.values()) / row["N"]
                    self.assertTrue(close(alpha_from(row), class_alpha + row["overhead"] / row["N"]))


def alpha_from(row):
    return row["B"] / row["N"]


if __name__ == "__main__":
    unittest.main()
