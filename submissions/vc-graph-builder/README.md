# VC Graph Builder

A `nanoagent.plugin/v0001` plugin, built on the structure of NanoAgent's reference plugin,
[arxiv-source](https://github.com/zeyuyang8/arxiv-source). Give it up to 15 YC companies; the agent builds
their knowledge graph (each company linked to its batch, location and industry tags, and competitors linked to
each other) and saves it to the workspace. The company facts come from a bundled 40-company snapshot of the YC
Startup Directory (`src/plugin/data/companies.json`), so every run reads the same data offline.

## Tools

| Tool | Does | Code |
|---|---|---|
| `lookup_companies` | Looks up companies by slug, with each node id the graph uses | `src/plugin/graph.py` |
| `save_graph` | Saves nodes and edges to `graphs/graph.json`; refuses duplicates and dangling edges | `src/plugin/graph.py` |
| `pin_graph` | Reference tool: the graph the rules give (the answer key, hidden from the agent) | `src/plugin/graph.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `build-graph` | Builds and saves the knowledge graph of 1 to 15 companies | `agent`, with `lookup_companies` and `save_graph`; reference `pin_graph` |

Example input: `{"companies": ["doordash", "instacart", "benchling", "amplitude", "segment"]}`: 14 nodes and
21 edges, with DoorDash competing with Instacart and Amplitude with Segment.

### Verifier

`verify_task` compares the submitted graph with the answer key in eight checks: `no-duplicates`,
`no-dangling-edges`, `no-missing-nodes`, `no-extra-nodes`, `nodes-exact` (kind and name),
`no-missing-edges`, `no-extra-edges` (edge direction counts) and `saved-file` (the workspace's
`graphs/graph.json` holds exactly the submitted graph). The rules live in `verifier/rules.py`.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions, tools, tasks
├── contract.py      # each tool's and task's typed input and output
├── src/plugin/      # the MCP server (__main__.py) and graph.py; data/ holds the company snapshot
├── tests/           # verifier tests: correct, missing, extra, wrong, malformed and boundary cases
├── ui/              # renderers (outputs drawn from their JSON Schema)
├── product/         # product page: product.yaml and icon.svg
└── verifier/        # deterministic verifier: rules.py, tools.py, task.py, checks.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

Publishing checks every plugin rule: push the plugin to a public GitHub repository and submit its URL
on RUSH Lab's Marketplace.
