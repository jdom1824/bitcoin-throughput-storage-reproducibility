import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from reproduce_decomposition import EXPECTED_PRIMARY, compute
from reproduce_historical_cases import (
    compute_march_class_records,
    compute_records,
    verify_snapshot,
)
from repro_lib import DATA, read_csv


class DecompositionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = compute()

    def test_primary_signed_sums_and_gross_absolute_shares(self):
        summary = self.results[("include", "all_outputs")]
        actual = {
            **summary["signed"],
            "share_C_mix": summary["gross_share_pct"]["C_mix"],
            "share_C_within": summary["gross_share_pct"]["C_within"],
            "share_delta_h": summary["gross_share_pct"]["delta_h"],
        }
        for key, expected in EXPECTED_PRIMARY.items():
            self.assertAlmostEqual(actual[key], expected, delta=2e-6)
        self.assertEqual(summary["transitions"], 188)
        self.assertLess(summary["max_abs_residual"], 2e-8)

    def test_all_views_and_policies_reconcile(self):
        for summary in self.results.values():
            self.assertEqual(summary["transitions"], 188)
            self.assertLess(summary["max_abs_residual"], 2e-8)

    def test_historical_cases_are_recalculated_and_match_snapshot(self):
        records = compute_records()
        verify_snapshot(records)
        self.assertEqual(
            [(row["period_from"], row["period_to"]) for row in records],
            [("2024-03", "2024-04"), ("2023-10", "2023-11"), ("2010-10", "2010-11")],
        )
        for row in records:
            self.assertLess(abs(row["rate_identity_residual"]), 1e-12)
            self.assertLess(abs(row["decomposition_residual"]), 2e-8)
        # Archived J7 values are assertions only; all actual values above are
        # calculated from the monthly aggregates, never loaded from Table 8.
        references = {
            ("2024-03", "2024-04"): {
                "throughput_change_pct": 28.576313753941474,
                "serialized_storage_growth_pct": -2.9552284044842225,
                "delta_alpha_bytes_tx": -171.405988692,
                "C_mix_bytes_tx": -9.41181123602,
                "C_within_bytes_tx": -161.986902687,
                "delta_h_bytes_tx": -0.00727476896601,
            },
            ("2023-10", "2023-11"): {
                "throughput_change_pct": 67.32144428728664,
                "serialized_storage_growth_pct": -0.5821019765114732,
                "delta_alpha_bytes_tx": -311.752304076,
                "C_mix_bytes_tx": -45.6108814,
                "C_within_bytes_tx": -266.125648483,
                "delta_h_bytes_tx": -0.0157741929445,
            },
            ("2010-10", "2010-11"): {
                "throughput_change_pct": 355.46827934566016,
                "serialized_storage_growth_pct": 270.0999737769685,
                "delta_alpha_bytes_tx": -60.2996786113,
                "C_mix_bytes_tx": 62.0999264091,
                "C_within_bytes_tx": -96.7566277685,
                "delta_h_bytes_tx": -25.6429772519,
            },
        }
        for row in records:
            key = (row["period_from"], row["period_to"])
            for field, expected in references[key].items():
                self.assertAlmostEqual(row[field], expected, delta=2e-8)

    def test_march_april_class_contributions_reconcile(self):
        rows = compute_march_class_records()
        self.assertEqual(len(rows), 12)
        self.assertAlmostEqual(
            sum(row["C_mix_bytes_tx"] for row in rows),
            -9.411811236024684,
            delta=2e-8,
        )
        self.assertAlmostEqual(
            sum(row["C_within_bytes_tx"] for row in rows),
            -161.98690268658032,
            delta=2e-8,
        )

    def test_archived_e10_bootstrap_labels_are_semantically_mapped(self):
        rows = read_csv(DATA / "e10_bootstrap_reference.csv")
        selected = {
            row["statistic"]: row
            for row in rows
            if row["coinbase_view"] == "include" and row["policy"] == "all_outputs"
        }
        self.assertEqual(selected["F_mix_abs_share"]["source_statistic"], "F_within")
        self.assertEqual(selected["F_within_abs_share"]["source_statistic"], "F_comp")
        self.assertEqual(
            selected["F_mix_abs_share"]["estimate"],
            "0.254042798341",
        )
        self.assertEqual(
            selected["F_within_abs_share"]["estimate"],
            "0.725344579069",
        )
        self.assertEqual(
            selected["gross_to_net_C_mix"]["source_statistic"],
            "gross_net_within",
        )
        self.assertEqual(
            selected["gross_to_net_C_within"]["source_statistic"],
            "gross_net_comp",
        )


if __name__ == "__main__":
    unittest.main()
