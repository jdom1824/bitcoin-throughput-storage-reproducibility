# H1 and E10 statistical settings and archived outputs

This document records the previously validated settings and output status inspected for J13-A. It does not claim to rerun the bootstrap.

## H1 — Temporal variation in monthly serialized bytes per transaction

- Statistic: monthly P90/P10 ratio of α.
- Material-variation threshold: 1.10; the reported support criterion requires the lower 95% interval to exceed 1.10.
- Primary procedure: circular moving-block bootstrap, 2,000 replicates, six-month blocks, seed 20261203.
- Sensitivity settings: 3, 6, and 12-month blocks for monthly values; 7, 28, and 90-day blocks for daily values; 2,000 replicates and seed 20261203.
- The archived primary monthly results in h1_intensity_summary_reference.csv are 2.147989 with interval [1.493181, 2.956426] for include and 1.738686 with interval [1.483028, 3.709161] for exclude.
- h1_bootstrap_reference.csv preserves the separate E12 block-length sensitivity export. Its six-month interval differs slightly from the primary H1 export because it is a distinct archived bootstrap run. The package retains both source outputs rather than silently substituting one for the other.

The scripts in this milestone do not regenerate these confidence intervals.

## E10 — Symmetric composition/within-class decomposition

- Population: 189 complete UTC calendar months and 188 adjacent transitions.
- Primary view and policy: coinbase included, all_outputs. Sensitivities: coinbase excluded and/or payment_only.
- Absent class convention: p = 0 and s = 0 at the missing endpoint; the entry/exit split is a symmetric bookkeeping convention, not a unique causal attribution.
- Gross contribution denominator: sum over transitions of |C_mix| + |C_within| + |Δh|. Signed sums are reported separately and are not used as this denominator.
- Rare-class sensitivity threshold in the archived protocol: pooled share below 0.0001.
- Archived bootstrap: circular six-month blocks, 2,000 replicates, seed 271828; only adjacent pairs that remain within a sampled chronological block are retained.
- The original E10 source labels are reversed for both component shares and gross-to-net ratios. The package maps source F_within to F_mix_abs_share; source F_comp to F_within_abs_share; source gross_net_within to gross_to_net_C_mix; source gross_net_comp to gross_to_net_C_within; and leaves F_overhead unchanged. Each output row retains source_statistic so the relabeling is auditable.
- e10_bootstrap_reference.csv contains the existing estimates, intervals, and settings for all recorded view/policy combinations after that semantic mapping. Estimates and confidence intervals were not recalculated.

The package recalculates all 188 deterministic decompositions from monthly class counts and byte totals, then checks their signed sums and gross absolute shares. It does not regenerate the E10 bootstrap intervals. The Phase I protocol was written after Phase G results were available and is exploratory rather than a preregistered confirmatory analysis.

## Source records

The H1 main summary and sensitivity exports, E10 bootstrap summary, E10/E11 manifest, original analysis script, and protocol are identified by relative source path and SHA-256 in source_manifest.json. The archived outputs remain references, not inputs to the new deterministic calculations.
