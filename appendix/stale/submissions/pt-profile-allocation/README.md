# Profile Allocation

Give the agent a risk profile and ten scored stocks; it builds the best allocation the limits allow. This is PersonalTrader's portfolio agent under a deterministic risk layer, as a checkable task.

## Tools

- `get_universe`: read one of five fixed cases with the position cap, sector cap, cash floor and the scored stocks.
- `pin_optimum`: the answer key. NanoAgent runs it out of the model's sight; its output is the ground truth the verifier compares with. Not in the task's tools.

Task `allocate-portfolio` (agent): read the limits and scores with `get_universe`, then choose weights and cash. The verifier checks every limit and requires the exact optimal total score; any optimal allocation passes.

Cases: `conservative`, `moderate`, `aggressive`, `all-negative` (all cash is best), `bad-limits` (a cash floor of 120%: invalid input).

## Layout

- `nanoagent.yaml`: the manifest (tools, task, instructions).
- `contract.py`: typed input and output of every tool and task.
- `src/plugin/`: the MCP server (`__main__.py`), the tools (`tools.py`), the rules (`rules.py`) and the fixed data (`data.py`).
- `verifier/`: the deterministic verifier: one module for the tools (`tools.py`), one for the task (`task.py`), shared `checks.py`.
- `tests/`: tests of the rules, the tools and the verifier (correct, wrong, missing, malformed and boundary results).
- `ui/`, `product/`: how outputs are drawn, and the product page.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

The data is fixed and there is no network access, so every run gives the same result.
