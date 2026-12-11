# Security, privacy, and rights review

## Local package inspection

The package was checked for credential-like strings, private keys, SSH keys, RPC user/password fields, private RPC endpoints, internal IP addresses, personal absolute filesystem paths, and unrelated project files. None were found in the package contents. Source locations in source_manifest.json are project-relative. The package contains compact monthly aggregates and derived result snapshots, not raw block data, Parquet chunks, machine telemetry, or author photographs.

The GitHub Actions workflow uses only the checked-out package data and the standard Python runtime. It has no RPC, credential, Radxa, private service, or undocumented dataset dependency.

## Rights and license status

- David Melo confirmed sole creator and rights-holder status for the code, scripts, and derived data in this package.
- Python software in `scripts/` and `tests/` is licensed under MIT; bundled CSV files in `data/` are licensed under CC BY 4.0.
- `CITATION.cff` and `.zenodo.json` identify David Melo as the sole creator and include the INAOE affiliation.
- The released CSVs are compact derived aggregates and archived result references. The original Phase G/Phase I exports, original analysis scripts, Parquet chunks, raw block files, and manuscript source are not included.
- The release and DOI are created only after the package files and metadata are validated.

## Publication record

The public repository is https://github.com/jdom1824/bitcoin-throughput-storage-reproducibility. The unavailable canonical index and Bitcoin Core per-height sample records remain documented reproducibility limitations; they are not presented as independently verified evidence in this package.
