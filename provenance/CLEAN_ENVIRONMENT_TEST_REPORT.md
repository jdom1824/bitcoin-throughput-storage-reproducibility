# Clean-environment reproducibility test report

## Environment and isolation

- Runtime: Python 3.12.14.
- A fresh virtual environment was created outside the package directory.
- The package was copied into a separate temporary directory; commands ran with no access to the original project tree.
- requirements.txt was installed with pip in offline/no-index mode. It declares no third-party dependencies; no package or dataset was downloaded.

## Reproduction commands

The integrity verifier, imbalance script, decomposition script, historical-case script, and unittest discovery command all exited successfully in the clean copy.

The test suite passed all 10 tests:

- Three monthly coverage, rate-identity, and class-reconciliation checks.
- Two monthly imbalance checks.
- Five decomposition, historical-case, March–April class, and archived E10 label-mapping checks.

The regenerated monthly aggregate and monthly class CSVs from the original Phase G aggregate source files were byte-identical to the packaged input CSVs. The comparison used local source exports only; it was not a new blockchain extraction.

## Results observed

- Coinbase included: 65/107 rising-throughput transitions (60.75%), comprising 10 decreasing, 12 stable, and 43 positive subproportional storage-growth transitions.
- Coinbase excluded: 69/110 (62.73%), comprising 14 decreasing, 11 stable, and 44 positive subproportional transitions.
- The three selected historical cases were recalculated from the aggregate data and matched the expected periods and stored derived snapshots.
- All 188 decompositions reconciled within 1.3 × 10⁻¹³ B/tx in the primary view. The primary gross absolute shares were 25.404% composition, 72.534% within-class size, and 2.061% overhead.
- March–April 2024 class counts, byte totals, and midpoint component values matched all 12 archived J7 class rows, including the absent-as-zero convention.

## Tamper tests

1. Appending a newline to a packaged monthly CSV without updating SHA256SUMS caused verify_integrity.py to fail on the checksum mismatch.
2. Increasing a monthly transaction count, then updating both its declared data checksum and the checksum manifest, allowed the integrity check to pass but caused the accounting/decomposition tests to fail because monthly class counts no longer reconciled.

Thus the manifest detects accidental or unrefreshed changes, while the analytical tests also detect a semantically inconsistent input even when its file hash is updated.

## Limits

This clean run does not establish independent provenance for the missing canonical block-hash index and does not reproduce the unavailable per-height Bitcoin Core v25 comparison. H1 and E10 bootstrap intervals are included as archived references but were not recalculated. The author approved MIT licensing for Python software in `scripts/` and `tests/`, and CC BY 4.0 for CSV files in `data/`; see `LICENSES.md`.

## v1.0.0 release-candidate recheck (2026-12-11)

The current release-candidate tree, including its license and Zenodo metadata files, was copied to `/private/tmp/zenodo-v1-clean-copy-final-20261211` without `.git`, bytecode caches, or virtual environments. It was tested in a fresh Python 3.12.14 virtual environment outside the package, using offline installation from `requirements.txt` (no third-party dependencies).

- SHA-256 verification passed for all 32 listed package files.
- All reproduction commands completed successfully. The primary monthly result remained 65/107 (60.75%); the coinbase-excluded result remained 69/110 (62.73%).
- All 10 unit tests passed.
- The primary decomposition remained 25.404% composition, 72.534% within-class size, and 2.061% overhead; the maximum identity residual was 1.28 × 10⁻¹³ B/tx.
- YAML/JSON parsing passed for `CITATION.cff`, `.zenodo.json`, and `provenance/source_manifest.json`; the citation metadata contains one creator, David Melo, and version `v1.0.0`.

This validates the packaged aggregate calculations and metadata syntax. It does not rerun the historical block extraction, bootstrap procedures, or unavailable per-height Bitcoin Core comparisons described above.
