#!/usr/bin/env python3
"""Select and recalculate the three Table 8 monthly cases from source aggregates."""
import argparse
import csv
import math
import sys

from repro_lib import (
    DATA,
    classify_pair,
    close,
    decompose_pair,
    load_classes,
    load_monthly,
    rates,
)
from repro_lib import decompose_pair

CASE_LABELS = {
    "decreasing": "omega_decreasing",
    "stable": "omega_stable",
    "positive_subproportional": "subproportional",
}
FIELDS = (
    "period_from",
    "period_to",
    "classification",
    "lambda0_tx_s",
    "lambda1_tx_s",
    "omega0_bytes_s",
    "omega1_bytes_s",
    "alpha0_bytes_tx",
    "alpha1_bytes_tx",
    "throughput_change_pct",
    "serialized_storage_growth_pct",
    "delta_alpha_bytes_tx",
    "absolute_intensity_change_bytes_tx",
    "relative_intensity_change_pct",
    "C_mix_bytes_tx",
    "C_within_bytes_tx",
    "delta_h_bytes_tx",
    "rate_identity_residual",
    "decomposition_residual",
)
CLASS_FIELDS = (
    "class",
    "tx_count_from",
    "tx_count_to",
    "serialized_tx_bytes_from",
    "serialized_tx_bytes_to",
    "share_from",
    "share_to",
    "mean_size_from_bytes_tx",
    "mean_size_to_bytes_tx",
    "C_mix_bytes_tx",
    "C_within_bytes_tx",
    "net_contribution_bytes_tx",
)


def compute_records():
    monthly, periods = load_monthly()
    classes = load_classes(monthly, periods)
    transitions = []
    for period0, period1 in zip(periods, periods[1:]):
        classified = classify_pair(monthly[(period0, "include")], monthly[(period1, "include")])
        transitions.append((period0, period1, classified))
    records = []
    for category, label in CASE_LABELS.items():
        candidates = [
            (period0, period1, result)
            for period0, period1, result in transitions
            if result["category"] == category
        ]
        if not candidates:
            raise AssertionError(f"no candidate transitions for {category}")
        period0, period1, result = min(
            candidates,
            key=lambda item: (-item[2]["delta_ln_lambda"], item[0], item[1]),
        )
        row0 = monthly[(period0, "include")]
        row1 = monthly[(period1, "include")]
        lambda0, omega0, alpha0 = rates(row0)
        lambda1, omega1, alpha1 = rates(row1)
        decomposition = decompose_pair(
            period0, period1, "include", "all_outputs", monthly, classes
        )
        rate_residual = (omega1 / omega0) - (lambda1 / lambda0) * (alpha1 / alpha0)
        records.append({
            "period_from": period0,
            "period_to": period1,
            "classification": label,
            "lambda0_tx_s": lambda0,
            "lambda1_tx_s": lambda1,
            "omega0_bytes_s": omega0,
            "omega1_bytes_s": omega1,
            "alpha0_bytes_tx": alpha0,
            "alpha1_bytes_tx": alpha1,
            "throughput_change_pct": 100.0 * (lambda1 / lambda0 - 1.0),
            "serialized_storage_growth_pct": 100.0 * (omega1 / omega0 - 1.0),
            "delta_alpha_bytes_tx": alpha1 - alpha0,
            "absolute_intensity_change_bytes_tx": abs(alpha1 - alpha0),
            "relative_intensity_change_pct": 100.0 * (alpha1 / alpha0 - 1.0),
            "C_mix_bytes_tx": decomposition["C_mix"],
            "C_within_bytes_tx": decomposition["C_within"],
            "delta_h_bytes_tx": decomposition["delta_h"],
            "rate_identity_residual": rate_residual,
            "decomposition_residual": decomposition["residual"],
        })
    return records


def compute_march_class_records():
    monthly, periods = load_monthly()
    classes = load_classes(monthly, periods)
    period0, period1 = "2024-03", "2024-04"
    row0 = monthly[(period0, "include")]
    row1 = monthly[(period1, "include")]
    categories = sorted({
        category
        for period in periods
        for category in classes[(period, "include", "all_outputs")]
    })
    result = []
    for category in categories:
        class0 = classes[(period0, "include", "all_outputs")].get(
            category, {"N": 0, "Q": 0, "O": 0}
        )
        class1 = classes[(period1, "include", "all_outputs")].get(
            category, {"N": 0, "Q": 0, "O": 0}
        )
        p0 = class0["N"] / row0["N"]
        p1 = class1["N"] / row1["N"]
        s0 = class0["Q"] / class0["N"] if class0["N"] else 0.0
        s1 = class1["Q"] / class1["N"] if class1["N"] else 0.0
        mix = (s0 + s1) / 2.0 * (p1 - p0)
        within = (p0 + p1) / 2.0 * (s1 - s0)
        result.append({
            "class": category,
            "tx_count_from": class0["N"],
            "tx_count_to": class1["N"],
            "serialized_tx_bytes_from": class0["Q"],
            "serialized_tx_bytes_to": class1["Q"],
            "share_from": p0,
            "share_to": p1,
            "mean_size_from_bytes_tx": s0 if class0["N"] else "",
            "mean_size_to_bytes_tx": s1 if class1["N"] else "",
            "C_mix_bytes_tx": mix,
            "C_within_bytes_tx": within,
            "net_contribution_bytes_tx": mix + within,
        })
    total = decompose_pair(
        period0, period1, "include", "all_outputs", monthly, classes
    )
    if not close(sum(row["C_mix_bytes_tx"] for row in result), total["C_mix"]):
        raise AssertionError("March–April class composition effects do not reconcile")
    if not close(sum(row["C_within_bytes_tx"] for row in result), total["C_within"]):
        raise AssertionError("March–April class size effects do not reconcile")
    return result


def read_snapshot(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_records(path, records, fields=FIELDS):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in records:
            writer.writerow({
                key: row[key] if (
                    key in ("period_from", "period_to", "classification", "class")
                    or row[key] == ""
                )
                else format(row[key], ".15g")
                for key in fields
            })


def verify_snapshot(records):
    snapshot = read_snapshot(DATA / "historical_cases.csv")
    if len(snapshot) != len(records):
        raise AssertionError("historical-case snapshot row count differs")
    for actual, expected in zip(records, snapshot):
        for key in ("period_from", "period_to", "classification"):
            if actual[key] != expected[key]:
                raise AssertionError(f"historical-case {key}: {actual[key]} != {expected[key]}")
        for key in FIELDS[3:]:
            if not close(actual[key], float(expected[key]), tolerance=2e-8):
                raise AssertionError(
                    f"historical-case {actual['period_from']} to {actual['period_to']} "
                    f"{key}: {actual[key]} != {expected[key]}"
                )
    expected_periods = [("2024-03", "2024-04"), ("2023-10", "2023-11"), ("2010-10", "2010-11")]
    actual_periods = [(row["period_from"], row["period_to"]) for row in records]
    if actual_periods != expected_periods:
        raise AssertionError(f"selected historical cases differ: {actual_periods}")
    class_snapshot = read_snapshot(DATA / "march_april_2024_class_contributions.csv")
    class_records = compute_march_class_records()
    if len(class_snapshot) != len(class_records):
        raise AssertionError("March–April class contribution snapshot row count differs")
    for actual, expected in zip(class_records, class_snapshot):
        if actual["class"] != expected["class"]:
            raise AssertionError("March–April class contribution ordering differs")
        for key in CLASS_FIELDS[1:]:
            if actual[key] == "" or expected[key] == "":
                if actual[key] != expected[key]:
                    raise AssertionError(f"March–April class {key} missing-value convention differs")
            elif not close(float(actual[key]), float(expected[key]), tolerance=2e-8):
                raise AssertionError(
                    f"March–April class {actual['class']} {key}: "
                    f"{actual[key]} != {expected[key]}"
                )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--write-reference",
        action="store_true",
        help="maintainer-only: replace the derived historical_cases.csv snapshot",
    )
    args = parser.parse_args()
    records = compute_records()
    if args.write_reference:
        write_records(DATA / "historical_cases.csv", records)
        class_records = compute_march_class_records()
        write_records(
            DATA / "march_april_2024_class_contributions.csv",
            class_records,
            CLASS_FIELDS,
        )
        print("Recalculated historical-case CSVs from packaged monthly aggregates.")
    else:
        verify_snapshot(records)
        print("Historical-case and March–April class snapshots match source-aggregate recalculations.")
    for row in records:
        print(
            f"{row['period_from']} to {row['period_to']} ({row['classification']}): "
            f"TPS {row['throughput_change_pct']:.2f}%; "
            f"serialized growth {row['serialized_storage_growth_pct']:.2f}%; "
            f"alpha {row['alpha0_bytes_tx']:.3f} to {row['alpha1_bytes_tx']:.3f} B/tx; "
            f"delta alpha {row['delta_alpha_bytes_tx']:.6f} B/tx; "
            f"Cmix={row['C_mix_bytes_tx']:.6f}, "
            f"Cwithin={row['C_within_bytes_tx']:.6f}, "
            f"delta_h={row['delta_h_bytes_tx']:.6f} B/tx"
        )


if __name__ == "__main__":
    main()
