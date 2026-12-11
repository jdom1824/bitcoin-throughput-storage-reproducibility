#!/usr/bin/env python3
"""Apply the documented semantic mapping to archived E10 bootstrap labels."""
import argparse
import csv
from pathlib import Path

STATISTIC_MAP = {
    "F_within": "F_mix_abs_share",
    "F_comp": "F_within_abs_share",
    "F_overhead": "F_overhead_abs_share",
    "gross_net_within": "gross_to_net_C_mix",
    "gross_net_comp": "gross_to_net_C_within",
}
FIELDS = (
    "coinbase_view",
    "policy",
    "statistic",
    "source_statistic",
    "estimate",
    "ci95_lower",
    "ci95_upper",
    "bootstrap_replicates",
    "block_length_months",
    "seed",
)


def map_rows(source):
    rows = []
    with source.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            old = row["statistic"]
            if old not in STATISTIC_MAP:
                raise ValueError(f"unrecognized archived E10 statistic: {old}")
            rows.append({
                "coinbase_view": row["coinbase_view"],
                "policy": row["policy"],
                "statistic": STATISTIC_MAP[old],
                "source_statistic": old,
                "estimate": row["estimate"],
                "ci95_lower": row["ci95_lower"],
                "ci95_upper": row["ci95_upper"],
                "bootstrap_replicates": row["bootstrap_replicates"],
                "block_length_months": row["block_length_months"],
                "seed": row["seed"],
            })
    expected = len(("include", "exclude")) * len(("all_outputs", "payment_only")) * len(STATISTIC_MAP)
    if len(rows) != expected:
        raise ValueError(f"expected {expected} archived rows, found {len(rows)}")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    rows = map_rows(args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} semantically mapped rows; estimates and intervals were not recalculated.")


if __name__ == "__main__":
    main()
