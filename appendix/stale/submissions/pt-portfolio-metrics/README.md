# Portfolio Metrics

Give the agent a fixed portfolio NAV series; it reports cumulative return, annualized volatility, Sharpe ratio and maximum drawdown. Part of PersonalTrader's performance evaluation.

## Tools

- `get_nav`: read one of four fixed cases (`main`, `flat`, `two-rows`, `bad-nav`) with the risk-free rate, periods per year and exact summary numbers.
- `pin_metrics`: the answer key. NanoAgent runs it out of the model's sight; its output is the ground truth the verifier compares with. Not in the task's tools.

Task `compute-metrics` (agent): read the series with `get_nav`, then report the four metrics, `null` for undefined ones and status `invalid-input` for an invalid series. The verifier compares each metric with the answer key (tolerance 1e-4).

Cases: `main` (60 days, normal), `flat` (volatility 0, Sharpe undefined), `two-rows` (one return, volatility undefined), `bad-nav` (a NAV of 0, invalid).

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
