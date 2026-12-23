# s6 — Brexit polling analysis (DuckDB)

## Structure
- `data/brexit.csv`: raw polling dataset (127 rows)
- `scripts/estimate_outcome.sql`: sample-size-weighted Leave/Remain estimate (final 30 days)
- `scripts/compare_by_poll_type.sql` / `.R`: Online vs Telephone comparison (DuckDB SQL & `dplyr`)
- `scripts/audit_poll_share_sums.sql`: row-level audit of `leave + remain + undecided`

## How to run (from project root)
duckdb -c "$(cat scripts/estimate_outcome.sql)"
duckdb -c "$(cat scripts/compare_by_poll_type.sql)"
duckdb -c "$(cat scripts/audit_poll_share_sums.sql)"
Rscript scripts/compare_by_poll_type.R

## Model & provider
- `github-copilot/gpt-6-luna` (checked 2026-12-23 — validated DuckDB SQL vs `dplyr` vs Python stdlib; audited row sums)
