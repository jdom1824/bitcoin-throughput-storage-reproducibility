# Bitcoin throughput–storage reproducibility package

This repository contains a lightweight verification milestone for the manuscript “Unraveling Bitcoin's Throughput–Storage Imbalance Through Transaction Type Evolution.”

## Scope

The packaged monthly aggregates reproduce the reported finite-window classification, three selected monthly cases, and the symmetric composition/within-class/overhead decomposition. The calculations use transaction and byte aggregates exported by the completed Phase G pipeline. The output files in data are compact derived aggregates; the original daily aggregate source is identified by checksum in provenance/source_manifest.json.

These checks reproduce results from the supplied aggregates. They do not reconstruct Bitcoin from blk files and do not independently validate the original extraction against a complete canonical Bitcoin Core chain index. That is a separate, resource-intensive task. The complete block-hash reference and per-height Bitcoin Core comparison records were not available in the local project tree when this package was prepared.

The H1 bootstrap CSVs are included as archived result references. E10 bootstrap statistics are included with a documented semantic relabeling and a source_statistic column; estimates and intervals are unchanged. This first milestone does not rerun either bootstrap. See provenance/STATISTICAL_REPRODUCIBILITY.md.

## Software requirements

- Python 3.12.14 for the tested environment and GitHub Actions.
- Standard library only; requirements.txt intentionally declares no third-party packages.
- No Bitcoin Core, blockchain copy, Radxa, RPC endpoint, API key, or network download is used by the reproduction commands.

## Install and run

From the repository root on macOS or Linux:

    python3.12 -m venv .venv
    . .venv/bin/activate
    python -m pip install -r requirements.txt
    python scripts/verify_integrity.py
    python scripts/reproduce_imbalance.py
    python scripts/reproduce_decomposition.py
    python scripts/reproduce_historical_cases.py
    python -m unittest discover -s tests -v

No package installation beyond creating the virtual environment is required. The pip command succeeds without downloading dependencies.

## Expected verification

The imbalance calculation reports:

- Coinbase included: 107 rising-throughput transitions; 10 decreasing-storage, 12 stable-storage, and 43 positive subproportional transitions; 65/107 = 60.75%.
- Coinbase excluded: 110 rising-throughput transitions; 14 decreasing-storage, 11 stable-storage, and 44 positive subproportional transitions; 69/110 = 62.73%.

The categories are disjoint. Decreasing and stable storage are included in the manuscript's combined “less-than-proportional” count, but are distinguished from positive, subproportional storage growth.

The primary all-output, coinbase-included decomposition reports signed sums of approximately +155.878821 B/tx for the total change, +1,011.976146 B/tx for composition, −775.993701 B/tx for within-class size, and −80.103624 B/tx for block overhead. Gross absolute contribution shares are approximately 25.404%, 72.534%, and 2.061%, respectively. The script also prints both coinbase views and both output policies.

The historical-case script recalculates, in order, March–April 2024, October–November 2023, and October–November 2010 from the monthly aggregates. It checks both the throughput–storage identity and the additive decomposition with unrounded source values.

data/march_april_2024_class_contributions.csv separately exposes the recalculated March–April 2024 class counts, byte totals, shares, mean sizes, and midpoint components. An absent class has a zero share and uses a zero size only for the stated accounting convention; its empirical mean is left blank.

The storage tolerance and elasticity cutoff are different criteria: storage is classified as stable when the absolute log change is at most ln(1.01); a positive storage increase above that tolerance is called subproportional only when its elasticity is strictly between zero and 0.95.

## Optional regeneration of compact data files

The package can run without the original Phase G aggregate exports. Authors who retain those source exports can regenerate the two monthly input files with the included standard-library preparation script:

    python scripts/prepare_derived_data.py \
      --monthly-source PATH_TO_PHASE_G_MONTHLY_METRICS_CSV \
      --daily-class-source PATH_TO_PHASE_G_DAILY_TRANSACTION_CLASS_CSV \
      --output-dir PATH_TO_OUTPUT_DIRECTORY

For the exclude-coinbase view, the measured storage payload is the serialized byte total of non-coinbase transactions and block overhead is zero. For the include view, storage payload is the complete serialized block payload. The script verifies that class transaction counts, output counts, and serialized transaction bytes reconcile for each month, view, and policy.

## Integrity

provenance/SHA256SUMS lists the SHA-256 checksum of every package file except the checksum list itself. Run scripts/verify_integrity.py before the calculations. The verifier fails on changed, missing, or unlisted files. The source_manifest.json records checksums of the available source artifacts; it explicitly marks unavailable artifacts without inventing hashes.

## Licenses and citation

- Python software in `scripts/` and `tests/` is licensed under the MIT License in `LICENSE`.
- CSV files in `data/` are licensed under CC BY 4.0; see `data/LICENSE-CC-BY-4.0`.
- The Zenodo metadata declares David Melo as the sole creator, with INAOE affiliation. `LICENSES.md` documents the scope of each license.
- The repository includes `CITATION.cff` for citation metadata. Cite the version-specific Zenodo DOI after the v1.0.0 record is available.

## Known limitations and publication status

1. The archived Phase G summary reports matching hashes for all 870,401 heights, but the canonical hash-index CSV it references was not present in the accessible local tree. Its independent origin and checksum therefore remain unverified here.
2. The record of comparison against Bitcoin Core v25 is available only as a summary: 13 selected blocks, 24,727 transactions, and 70,886 outputs. Per-height records and the exact selected heights were not found, so this package cannot independently recalculate that comparison.
3. The monthly results derive from existing Phase G exports and do not validate the extraction pipeline against raw blockchain data.
4. The archived H1/E10 bootstrap results are documented, not rerun by this milestone.
5. The compact derived CSVs and archived result references are included in this package for release at the author's direction. The original full Phase G/Phase I exports, Parquet chunks, block files, and original analysis scripts are not included.
6. The public repository is https://github.com/jdom1824/bitcoin-throughput-storage-reproducibility. The release is tagged v1.0.0.

The package is suitable for reviewer-style aggregate verification, but it is not a complete independent validation of Bitcoin history.
