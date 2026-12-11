#!/usr/bin/env python3
"""Reconstruct the monthly transition categories from the packaged aggregates."""
from collections import Counter

from repro_lib import VIEWS, classify_pair, load_monthly

EXPECTED = {
    "include": {"rising": 107, "decreasing": 10, "stable": 12, "positive_subproportional": 43},
    "exclude": {"rising": 110, "decreasing": 14, "stable": 11, "positive_subproportional": 44},
}


def compute():
    monthly, periods = load_monthly()
    result = {}
    for view in VIEWS:
        counts = Counter()
        for period0, period1 in zip(periods, periods[1:]):
            classification = classify_pair(monthly[(period0, view)], monthly[(period1, view)])
            counts[classification["category"]] += 1
        rising = sum(counts[key] for key in ("decreasing", "stable", "positive_subproportional", "other_rising"))
        qualifying = sum(counts[key] for key in ("decreasing", "stable", "positive_subproportional"))
        result[view] = {
            "rising": rising,
            "not_rising": counts["throughput_not_rising_over_1pct"],
            "decreasing": counts["decreasing"],
            "stable": counts["stable"],
            "positive_subproportional": counts["positive_subproportional"],
            "other_rising": counts["other_rising"],
            "qualifying": qualifying,
            "all_transitions": sum(counts.values()),
        }
        expected = EXPECTED[view]
        for name, value in expected.items():
            actual = result[view][name]
            if actual != value:
                raise AssertionError(f"{view} {name}: expected {value}, computed {actual}")
        if result[view]["all_transitions"] != 188:
            raise AssertionError(f"{view}: expected 188 adjacent transitions")
        status_sum = (
            result[view]["not_rising"]
            + result[view]["decreasing"]
            + result[view]["stable"]
            + result[view]["positive_subproportional"]
            + result[view]["other_rising"]
        )
        if status_sum != 188:
            raise AssertionError(f"{view}: mutually exclusive statuses sum to {status_sum}, expected 188")
    return result


def main():
    result = compute()
    for view in VIEWS:
        row = result[view]
        percentage = 100 * row["qualifying"] / row["rising"]
        print(
            f"{view}: rising={row['rising']}; decreasing={row['decreasing']}; "
            f"stable={row['stable']}; positive_subproportional={row['positive_subproportional']}; "
            f"other_rising={row['other_rising']}; qualifying={row['qualifying']}/{row['rising']} "
            f"({percentage:.2f}%); total transitions={row['all_transitions']}"
        )


if __name__ == "__main__":
    main()
