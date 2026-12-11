#!/usr/bin/env python3
"""Reconstruct the monthly midpoint decomposition from packaged class aggregates."""
from repro_lib import POLICIES, VIEWS, all_decompositions, load_classes, load_monthly, summarize_decompositions

EXPECTED_PRIMARY = {
    "delta_alpha": 155.87882110417775,
    "C_mix": 1011.9761457974707,
    "C_within": -775.9937010059758,
    "delta_h": -80.10362368731785,
    "share_C_mix": 25.404279834059363,
    "share_C_within": 72.53445790685112,
    "share_delta_h": 2.061262259089525,
}


def compute():
    monthly, periods = load_monthly()
    classes = load_classes(monthly, periods)
    result = {}
    for view in VIEWS:
        for policy in POLICIES:
            rows = all_decompositions(view, policy, monthly, classes, periods)
            result[(view, policy)] = summarize_decompositions(rows)
    primary = result[("include", "all_outputs")]
    actual = {
        **primary["signed"],
        "share_C_mix": primary["gross_share_pct"]["C_mix"],
        "share_C_within": primary["gross_share_pct"]["C_within"],
        "share_delta_h": primary["gross_share_pct"]["delta_h"],
    }
    for key, expected in EXPECTED_PRIMARY.items():
        if abs(actual[key] - expected) > 2e-6:
            raise AssertionError(f"primary {key}: expected {expected}, computed {actual[key]}")
    if primary["transitions"] != 188 or primary["max_abs_residual"] > 2e-8:
        raise AssertionError("primary decomposition failed transition-count or identity checks")
    return result


def main():
    result = compute()
    for (view, policy), summary in result.items():
        signed = summary["signed"]
        shares = summary["gross_share_pct"]
        print(
            f"{view}/{policy}: transitions={summary['transitions']}; "
            f"signed delta_alpha={signed['delta_alpha']:.9f}, "
            f"C_mix={signed['C_mix']:.9f}, C_within={signed['C_within']:.9f}, "
            f"delta_h={signed['delta_h']:.9f}; "
            f"gross absolute shares C_mix={shares['C_mix']:.3f}%, "
            f"C_within={shares['C_within']:.3f}%, delta_h={shares['delta_h']:.3f}%; "
            f"max identity residual={summary['max_abs_residual']:.3g}"
        )


if __name__ == "__main__":
    main()
