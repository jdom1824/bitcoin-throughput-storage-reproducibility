#!/usr/bin/env python3
"""Create the compact reviewer CSVs from Phase G monthly/daily aggregate exports."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path


MONTHLY_FIELDS = (
    "period",
    "coinbase_view",
    "duration_seconds",
    "transactions",
    "outputs",
    "storage_payload_bytes",
    "transaction_payload_bytes",
    "block_overhead_bytes",
)
CLASS_FIELDS = (
    "period",
    "coinbase_view",
    "policy",
    "class",
    "tx_count",
    "output_count",
    "serialized_tx_bytes",
)
VIEWS = ("include", "exclude")
POLICIES = ("all_outputs", "payment_only")


def load_monthly_source(path):
    monthly = {}
    for row in csv.DictReader(path.open(newline="", encoding="utf-8")):
        if row["is_partial_period"].lower() != "false":
            continue
        view = row["coinbase_view"]
        q_bytes = int(row["transaction_payload_bytes"])
        overhead = int(row["block_overhead_bytes"]) if view == "include" else 0
        payload = q_bytes + overhead
        item = {
            "period": row["period"],
            "coinbase_view": view,
            "duration_seconds": int(row["calendar_duration_seconds"]),
            "transactions": int(row["transactions_in_view"]),
            "outputs": int(row["outputs_in_view"]),
            "storage_payload_bytes": payload,
            "transaction_payload_bytes": q_bytes,
            "block_overhead_bytes": overhead,
        }
        if payload - q_bytes != overhead:
            raise ValueError(f"payload accounting mismatch for {item['period']}/{view}")
        key = (item["period"], view)
        if key in monthly:
            raise ValueError(f"duplicate monthly source key: {key}")
        monthly[key] = item
    periods = sorted({period for period, _ in monthly})
    if len(periods) != 189 or periods[0] != "2009-02" or periods[-1] != "2024-10":
        raise ValueError("source must contain the 189 complete months from 2009-02 to 2024-10")
    for period in periods:
        for view in VIEWS:
            if (period, view) not in monthly:
                raise ValueError(f"missing monthly source row: {period}/{view}")
    return monthly, periods


def load_daily_classes(path, monthly):
    classes = defaultdict(lambda: [0, 0, 0])
    for row in csv.DictReader(path.open(newline="", encoding="utf-8")):
        period = row["utc_day"][:7]
        view = row["coinbase_view"]
        policy = row["dimension"]
        if (period, view) not in monthly or policy not in POLICIES:
            continue
        key = (period, view, policy, row["category"])
        values = classes[key]
        values[0] += int(row["tx_count"])
        values[1] += int(row["output_count"])
        values[2] += int(row["serialized_tx_bytes"])
    for period, view in monthly:
        expected = monthly[(period, view)]
        for policy in POLICIES:
            records = [values for key, values in classes.items() if key[:3] == (period, view, policy)]
            counts = tuple(sum(values[index] for values in records) for index in range(3))
            actual = (
                expected["transactions"],
                expected["outputs"],
                expected["transaction_payload_bytes"],
            )
            if counts != actual:
                raise ValueError(f"class aggregate mismatch for {period}/{view}/{policy}: {counts} != {actual}")
    return classes


def write_csv(path, fields, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--monthly-source", required=True, type=Path)
    parser.add_argument("--daily-class-source", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    monthly, periods = load_monthly_source(args.monthly_source)
    monthly_records = [monthly[(period, view)] for period in periods for view in VIEWS]
    classes = load_daily_classes(args.daily_class_source, monthly)
    class_records = [
        {
            "period": period,
            "coinbase_view": view,
            "policy": policy,
            "class": category,
            "tx_count": values[0],
            "output_count": values[1],
            "serialized_tx_bytes": values[2],
        }
        for (period, view, policy, category), values in sorted(classes.items())
    ]
    write_csv(args.output_dir / "monthly_aggregates.csv", MONTHLY_FIELDS, monthly_records)
    write_csv(args.output_dir / "monthly_class_aggregates.csv", CLASS_FIELDS, class_records)
    print(
        f"Wrote {len(monthly_records)} monthly rows and {len(class_records)} "
        f"monthly class rows for {len(periods)} complete UTC months."
    )


if __name__ == "__main__":
    main()
