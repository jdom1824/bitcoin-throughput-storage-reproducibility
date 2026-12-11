# Security, privacy, and rights review

## Local package inspection

The package was checked for credential-like strings, private keys, SSH keys, RPC user/password fields, private RPC endpoints, internal IP addresses, personal absolute filesystem paths, and unrelated project files. None were found in the package contents. Source locations in source_manifest.json are project-relative. The package contains compact monthly aggregates and derived result snapshots, not raw block data, Parquet chunks, machine telemetry, or author photographs.

The GitHub Actions workflow uses only the checked-out package data and the standard Python runtime. It has no RPC, credential, Radxa, private service, or undocumented dataset dependency.

## Rights and license status

- The author directed the public release of this compact package on 2026-12-11.
- No general software or data reuse license is granted by this release. The draft MIT placeholder was removed rather than represented as an approved license.
- The released CSVs are compact derived aggregates and archived result references. The original Phase G/Phase I exports, original analysis scripts, Parquet chunks, raw block files, and manuscript source are not included.
- `RIGHTS_AND_REUSE.md` records that all rights remain with their respective rights holders unless a separate license is granted.
- The Citation File Format metadata records the repository and release date; no DOI has been assigned.

## Publication record

The author directed the public release of this package on 2026-12-11. The public repository is https://github.com/jdom1824/bitcoin-throughput-storage-reproducibility. The unavailable canonical index and Bitcoin Core per-height sample records remain documented reproducibility limitations; they are not presented as independently verified evidence in this package.
