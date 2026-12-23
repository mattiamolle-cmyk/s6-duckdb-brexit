# Agent instructions

## Stack
- DuckDB SQL, R (>= 4.3, `dplyr`), Python (>= 3.11, standard library).

## Conventions
- Keep raw/intermediate data in `data/`, runnable scripts in `scripts/`, tests in `tests/`, generated outputs in `output/`, and archived prompts in `prompts/`.
- Keep changes minimal and strictly scoped to the request.

## Before declaring a task done
1. Run every script you modified in `scripts/`.
2. List `tests/` and execute all test files inside it matching the project stack.
3. In your final response, explicitly report every command you executed and its actual output or exit status.
4. Do not claim a check or test passes unless you actually ran it in this session.
