"""Shared standard-library routines for the J13-A reproducibility package."""
import calendar
import csv
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
THROUGHPUT_THRESHOLD = math.log(1.01)
STORAGE_TOLERANCE = math.log(1.01)
SUBPROPORTIONAL_ELASTICITY_MAX = 0.95
VIEWS = ("include", "exclude")
POLICIES = ("all_outputs", "payment_only")
EXPECTED_PERIODS = 189


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def month_seconds(period):
    year, month = (int(part) for part in period.split("-"))
    return calendar.monthrange(year, month)[1] * 86400


def expected_periods():
    periods = []
    year, month = 2009, 2
    while (year, month) <= (2024, 10):
        periods.append(f"{year:04d}-{month:02d}")
        month += 1
        if month == 13:
            year += 1
            month = 1
    return periods


def load_monthly():
    result = {}
    for source in read_csv(DATA / "monthly_aggregates.csv"):
        key = (source["period"], source["coinbase_view"])
        if key in result:
            raise ValueError(f"duplicate monthly key: {key}")
        row = {
            "period": source["period"],
            "view": source["coinbase_view"],
            "duration": int(source["duration_seconds"]),
            "N": int(source["transactions"]),
            "O": int(source["outputs"]),
            "B": int(source["storage_payload_bytes"]),
            "Q": int(source["transaction_payload_bytes"]),
            "overhead": int(source["block_overhead_bytes"]),
        }
        if row["duration"] != month_seconds(row["period"]):
            raise ValueError(f"duration mismatch for {key}")
        if row["N"] <= 0 or row["B"] <= 0 or row["Q"] <= 0:
            raise ValueError(f"nonpositive population or byte count: {key}")
        if row["B"] < row["Q"]:
            raise ValueError(f"storage payload is smaller than tx payload: {key}")
        if row["B"] - row["Q"] != row["overhead"]:
            raise ValueError(f"payload accounting mismatch: {key}")
        if row["view"] == "exclude" and row["overhead"] != 0:
            raise ValueError(f"excluded view must use zero overhead: {key}")
        result[key] = row
    periods = expected_periods()
    if len(periods) != EXPECTED_PERIODS:
        raise AssertionError("internal expected-period definition is inconsistent")
    actual_periods = sorted({period for period, _ in result})
    if actual_periods != periods:
        raise ValueError("monthly aggregate coverage is not 189 complete months from 2009-02 to 2024-10")
    if len(result) != EXPECTED_PERIODS * len(VIEWS):
        raise ValueError("monthly aggregate must contain one row per month and coinbase view")
    if any((period, view) not in result for period in periods for view in VIEWS):
        raise ValueError("a month/view aggregate is missing")
    return result, periods


def load_classes(monthly_windows, periods):
    result = defaultdict(dict)
    for source in read_csv(DATA / "monthly_class_aggregates.csv"):
        period = source["period"]
        view = source["coinbase_view"]
        policy = source["policy"]
        category = source["class"]
        if period not in periods or view not in VIEWS or policy not in POLICIES:
            raise ValueError(f"invalid class aggregate key: {(period, view, policy, category)}")
        key = (period, view, policy)
        if category in result[key]:
            raise ValueError(f"duplicate class aggregate key: {key + (category,)}")
        values = {
            "N": int(source["tx_count"]),
            "O": int(source["output_count"]),
            "Q": int(source["serialized_tx_bytes"]),
        }
        if values["N"] <= 0 or values["Q"] < 0 or values["O"] < 0:
            raise ValueError(f"invalid class counts or bytes: {key + (category,)}")
        result[key][category] = values
    for period in periods:
        for view in VIEWS:
            for policy in POLICIES:
                class_rows = result[(period, view, policy)]
                monthly_row = monthly_windows[(period, view)]
                class_n = sum(value["N"] for value in class_rows.values())
                class_q = sum(value["Q"] for value in class_rows.values())
                class_o = sum(value["O"] for value in class_rows.values())
                if (class_n, class_q, class_o) != (
                    monthly_row["N"], monthly_row["Q"], monthly_row["O"]
                ):
                    raise ValueError(
                        f"class rows do not reconcile for {(period, view, policy)}: "
                        f"N/Q/O={(class_n, class_q, class_o)} vs "
                        f"{(monthly_row['N'], monthly_row['Q'], monthly_row['O'])}"
                    )
    return result


def rates(row):
    return row["N"] / row["duration"], row["B"] / row["duration"], row["B"] / row["N"]


def classify_pair(row0, row1):
    lambda0, omega0, alpha0 = rates(row0)
    lambda1, omega1, alpha1 = rates(row1)
    delta_lambda = math.log(lambda1 / lambda0)
    delta_omega = math.log(omega1 / omega0)
    if delta_lambda <= THROUGHPUT_THRESHOLD:
        category = "throughput_not_rising_over_1pct"
        elasticity = None
    elif delta_omega < -STORAGE_TOLERANCE:
        category = "decreasing"
        elasticity = delta_omega / delta_lambda
    elif abs(delta_omega) <= STORAGE_TOLERANCE:
        category = "stable"
        elasticity = delta_omega / delta_lambda
    elif delta_omega > STORAGE_TOLERANCE:
        elasticity = delta_omega / delta_lambda
        if 0 < elasticity < SUBPROPORTIONAL_ELASTICITY_MAX:
            category = "positive_subproportional"
        else:
            category = "other_rising"
    else:
        category = "other_rising"
        elasticity = delta_omega / delta_lambda
    return {
        "category": category,
        "delta_ln_lambda": delta_lambda,
        "delta_ln_omega": delta_omega,
        "elasticity": elasticity,
        "lambda0": lambda0,
        "lambda1": lambda1,
        "omega0": omega0,
        "omega1": omega1,
        "alpha0": alpha0,
        "alpha1": alpha1,
    }


def decompose_pair(period0, period1, view, policy, monthly, classes):
    row0 = monthly[(period0, view)]
    row1 = monthly[(period1, view)]
    classes0 = classes[(period0, view, policy)]
    classes1 = classes[(period1, view, policy)]
    mix = 0.0
    within = 0.0
    for category in sorted(set(classes0) | set(classes1)):
        item0 = classes0.get(category, {"N": 0, "Q": 0, "O": 0})
        item1 = classes1.get(category, {"N": 0, "Q": 0, "O": 0})
        p0 = item0["N"] / row0["N"]
        p1 = item1["N"] / row1["N"]
        s0 = item0["Q"] / item0["N"] if item0["N"] else 0.0
        s1 = item1["Q"] / item1["N"] if item1["N"] else 0.0
        mix += (s0 + s1) / 2.0 * (p1 - p0)
        within += (p0 + p1) / 2.0 * (s1 - s0)
    overhead = row1["overhead"] / row1["N"] - row0["overhead"] / row0["N"]
    delta_alpha = row1["B"] / row1["N"] - row0["B"] / row0["N"]
    return {
        "delta_alpha": delta_alpha,
        "C_mix": mix,
        "C_within": within,
        "delta_h": overhead,
        "residual": delta_alpha - math.fsum((mix, within, overhead)),
    }


def all_decompositions(view, policy, monthly, classes, periods):
    return [
        (period0, period1, decompose_pair(period0, period1, view, policy, monthly, classes))
        for period0, period1 in zip(periods, periods[1:])
    ]


def summarize_decompositions(rows):
    signed = {
        key: math.fsum(result[key] for _, _, result in rows)
        for key in ("delta_alpha", "C_mix", "C_within", "delta_h")
    }
    gross = {
        key: math.fsum(abs(result[key]) for _, _, result in rows)
        for key in ("C_mix", "C_within", "delta_h")
    }
    denominator = math.fsum(gross.values())
    shares = {key: 100.0 * value / denominator for key, value in gross.items()}
    max_residual = max(abs(result["residual"]) for _, _, result in rows)
    return {
        "transitions": len(rows),
        "signed": signed,
        "gross_absolute": gross,
        "gross_share_pct": shares,
        "max_abs_residual": max_residual,
    }


def close(actual, expected, tolerance=2e-8):
    return math.isclose(actual, expected, rel_tol=1e-10, abs_tol=tolerance)
