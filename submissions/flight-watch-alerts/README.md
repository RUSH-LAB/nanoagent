# Flight Watch Alerts

A NanoAgent plugin with verifiable tasks, built on the alert rules of Flight Watch, a fare-alert app:
given a fare watch's price history and a target price, decide which price checks send an alert.

The rules:

1. A check whose fare is **above** the target never alerts, and it **resets** the alert history.
2. The first check at or below the target since a reset (or since the start) alerts.
3. After an alert, another check alerts only if its fare is at least **2% under the last alert's** fare
   **and** at least **12 hours** have passed since it. Both bounds are inclusive.

The price history is a fixed snapshot bundled with the plugin (`src/plugin/data/fare_history.json`), so
every run, on any computer, has the same correct answer. Each watch is built around one edge of the rules.

| Watch | What it exercises |
|---|---|
| `IAH-JFK-DEC` | 12 hours exactly, a drop under 2%, a reset, a fare equal to the target, a big drop too soon |
| `HOU-LAX-NOV` | exactly 2% after 11h59m (no alert) and after 12h00m (alert) |
| `IAH-ORD-JAN` | no alerts at the low target; many at a higher one |
| `AUS-SEA-FEB` | fares crossing the target, so dips alert again at once |
| `SFO-JFK-NYE` | 12 hours across New Year |
| `DFW-BOS-LEAP` | 12 hours across a leap day |

## Tools

| Tool | Does | Code |
|---|---|---|
| `list_checks` | Lists a watch's price checks, oldest first | `src/plugin/alerts.py` |
| `check_rule` | Decides whether one check alerts, given the target and the last alert since the last reset | `src/plugin/alerts.py` |
| `alert_schedule` | Applies the rules to the whole history: the reference answer, run out of the agent's sight | `src/plugin/alerts.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `list-checks` | Shows a fare watch's price history | `tool`, with `list_checks` |
| `find-alerts` | Works out which checks send an alert | `agent`, with `list_checks` and `check_rule`; reference `alert_schedule` |

In `find-alerts` the rules are code (`check_rule`), and the agent's job is the state it must carry from
check to check: which alert was last, and when a fare above the target resets it. The verifier compares the
submitted alerts with `alert_schedule`'s, scores the overlap, and is valid only on an exact match.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions, tools, tasks
├── contract.py      # each tool's and task's typed input and output
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # needed environment variable names (none)
├── src/plugin/      # the MCP server, the tools (alerts.py) and the bundled data/fare_history.json
├── tests/           # test_verifier.py: correct, wrong, missing, malformed and boundary cases
├── ui/              # renderers.js: outputs drawn from their JSON Schema
├── product/         # product.yaml and icon.svg
└── verifier/        # deterministic verifier: alerts.py, on contract instances, standard library only
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

The plugin needs no network and no environment variables.
