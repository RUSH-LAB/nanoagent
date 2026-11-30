# Trade Replay

Give the agent a fixed trade log; it replays the trades by the rules and reports the book and risk statistics. This checks the bookkeeping behind PersonalTrader's turnover and concentration metrics.

## Tools

- `get_trades`: read one of five fixed logs (`main`, `all-rejected`, `same-day`, `bad-rows`, `duplicate-ids`) in file order, with the starting cash and the final prices.
- `pin_replay`: the answer key. NanoAgent runs it out of the model's sight; its output is the ground truth the verifier compares with. Not in the task's tools.

Task `replay-trades` (agent): read the log with `get_trades`, replay it in date order, then report positions, cash, FIFO profit, fees, turnover, concentration, cash exposure and rejected trade ids. The verifier compares every field with the answer key.

Rules: sort by date then id; reject a buy above the cash and a sale above the shares held; FIFO lots; fees are not in realized profit. A log with duplicate trade ids is invalid.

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
