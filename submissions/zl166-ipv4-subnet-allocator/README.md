# IPv4 Subnet Allocator

Allocates deterministic, non-overlapping IPv4 subnets from host requirements.

## Tools

`allocate_subnets` places the smallest fitting blocks; `allocate-ipv4-subnets` returns allocations or a proven infeasible result.

## Layout

`contract.py` defines the values, `src/plugin/` performs placement, `verifier/` independently parses IPv4 integers and recomputes every allocation, and `tests/` covers fitting, forged sizes, malformed networks, and infeasibility.

## Develop and run

Run `uv sync --extra dev`, `uv run pytest`, and `uv run ruff check .`.
