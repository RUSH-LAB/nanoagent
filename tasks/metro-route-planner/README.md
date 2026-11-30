# Metro Route Planner

A NanoAgent plugin with a verifiable search task: on a fixed transit map, an agent finds the fastest route
between two stops that avoids closed stops, exploring the map one stop at a time.

The map is a fixed snapshot bundled with the plugin (`src/plugin/data/network.json`): 19 Houston-area stops
joined by rail and bus rides, each with its minutes. It is laid out so that the obvious answer is often wrong:
the train that looks direct loses to a bus with fewer minutes, closures force long detours or cut a goal off,
two stops sit in a separate part of the map, and one trip has two equally fast routes.

A route is right when it starts and ends at the right stops, every step is one ride, no stop repeats, no stop
is closed, the stated minutes are its real total, and that total equals the fastest possible. Any fastest
route passes, so ties are fine; a valid but slower route scores fastest/its minutes. When the goal cannot be
reached, the only right answer is `reachable: false`.

## Tools

| Tool | Does | Code |
|---|---|---|
| `list_stops` | Lists every stop | `src/plugin/routes.py` |
| `neighbors` | Lists the stops one ride away, with minutes and line | `src/plugin/routes.py` |
| `route_minutes` | Checks a route and totals its minutes | `src/plugin/routes.py` |
| `shortest_route` | The fastest route's minutes and the map's rides: the reference, run out of the agent's sight | `src/plugin/routes.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `list-stops` | Lists the network's stops | `tool`, with `list_stops` |
| `plan-route` | Finds the fastest route between two stops, avoiding closed ones | `agent`, with `list_stops`, `neighbors` and `route_minutes`; reference `shortest_route` |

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
├── src/plugin/      # the MCP server, the tools (routes.py) and the bundled data/network.json
├── tests/           # test_verifier.py: correct, wrong, missing, malformed and boundary cases
├── ui/              # renderers.js: outputs drawn from their JSON Schema
├── product/         # product.yaml and icon.svg
└── verifier/        # deterministic verifier: routes.py, on contract instances, standard library only
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

The plugin needs no network and no environment variables.
