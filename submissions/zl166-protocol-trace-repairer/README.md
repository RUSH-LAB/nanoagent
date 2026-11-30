# Protocol Trace Repairer

Finds the canonical zero- or one-event edit that makes a deterministic finite-state trace accepted.

## Tools

`repair_trace` enumerates accepted one-edit traces; `repair-protocol-trace` reports an insertion, deletion, replacement, unchanged trace, or unrepairable result.

## Layout

`contract.py` types the machine and repair, `src/plugin/` searches repairs, `verifier/` independently replays and enumerates them, and `tests/` cover accepted, repairable, unrepairable, and malformed machines.

## Develop and run

Run `uv sync --extra dev`, `uv run pytest`, and `uv run ruff check .`.
