# Dependency Order and Cycle Analyzer

A `nanoagent.plugin/v0001` plugin for this task:

> Produce a valid installation order for these components, or identify a
> dependency cycle that prevents installation.

Every result is a certificate checked by deterministic code. The graph is fixed,
provided entirely in the task input, and requires no downloads or API keys at
execution time. The host agent uses its own configured model credentials.

## Tools

| Tool | Input / purpose |
|---|---|
| `inspect_component` | `{graph, component}`; list immediate prerequisites and dependents, sorted by ID |
| `analyze_dependencies` | `{components, dependencies}`; compute an order or cycle for offline regression |

| Task | Runner | Available tools |
|---|---|---|
| `plan-installation` | `agent`; primary benchmark | `inspect_component` only |
| `analyze-dependencies` | `tool`; reproducible offline run | `analyze_dependencies` only |

Both tasks have the same typed graph input and certificate output. The agent
constructs its answer using the original graph, optionally inspecting neighbors.
It cannot call the full analyzer through the benchmark's tool list. Neither task
uses a pinned reference answer: any valid certificate is accepted.

### Exact specification

Input example:

```json
{
  "components": ["app", "database", "runtime"],
  "dependencies": [
    {"prerequisite": "runtime", "dependent": "database"},
    {"prerequisite": "database", "dependent": "app"}
  ]
}
```

Each dependency is the directed edge **prerequisite → dependent**. Component IDs
are case-sensitive strings, nonempty, without surrounding whitespace, and unique.
IDs are copied exactly; internal spaces and Unicode are allowed. No normalization
is performed. Every edge endpoint must occur in `components`; duplicate directed
edges are invalid. Reversing an edge gives a different edge. List order carries
no meaning. Self-loops are valid graph data and prove a cycle.

Outputs always contain all three fields:

```json
{"kind": "order", "order": ["runtime", "database", "app"], "cycle": []}
```

- An order contains **every declared component exactly once**, including isolated
  components. For every edge, the prerequisite's position must be strictly before
  the dependent's. The `cycle` field must be empty. Every valid order is accepted;
  there is no required tie-break. The empty graph has a valid empty order.
- A cyclic graph instead needs `kind: "cycle"`, `order: []`, and a closed simple
  directed cycle such as `["A", "B", "C", "A"]`. At least one edge is required.
  Every consecutive pair, including the closing step, must be an actual directed
  edge in the input. Except for the first ID repeated last, all IDs must be
  distinct. A self-loop is `["A", "A"]` only when edge A → A exists.
- Any one cycle suffices, including one in a disconnected part of the graph.
  A cycle need not include all components or downstream blocked dependents.
  Rotations of a cycle are valid; reversal is valid only if all reversed edges
  exist. A partial order is never accepted as a successful installation.
- Malformed types, extra/missing fields, unknown result kinds, invalid graph
  semantics, contradictory order/cycle fields, and missing outputs fail.
  Invalid graph data is an input error, never a fabricated cycle result.

For example, A → B and B → A permit
`{"kind":"cycle","order":[],"cycle":["A","B","A"]}`.
An unknown component in a cycle, a nonclosed path, or a reversed missing edge fails.

### Verification and execution

The runtime uses Kahn's algorithm with a lexicographic ready queue. When blocked,
iterative depth-first search extracts a real back-edge cycle, discarding any
partial installation order. Iteration avoids Python recursion-depth failures on
long chains. Sorting makes runtime output reproducible; verifier acceptance does
not require that sorting. Time is O(V log V + E log V) including adjacency sorting,
and memory is O(V + E), where V is components and E is dependencies.

The separate `verifier/` package imports no runtime implementation. It validates
the original graph independently, then checks a permutation and edge positions,
or a closed directed cycle edge by edge. The certificate itself proves either
installability or impossibility, so the verifier does not need to rerun a solver.
Order verification takes O(V + E); cycle verification takes O(V + E + C), where
C is the submitted certificate length. Diagnostics choose the lexicographically
first violated edge for stable messages. Neighbor-tool results must exactly match the supplied graph.
NanoAgent validates types before semantic checks, isolates verifier execution,
and repeats each check to enforce determinism. No model judges the result.

Both tools and verification perform no network requests, file writes, clock reads
or random choices. Permissions declare no network hosts and no writable paths.
Evidence and validation logs belong outside this repository.

## Layout

```text
nanoagent.yaml             Manifest, permissions, task instructions and tool exposure
contract.py               Typed task/tool graph inputs and certificate outputs
src/plugin/__main__.py    MCP stdio server
src/plugin/graph.py       Input validation, inspection, topological sort, cycle extraction
verifier/                 Independent deterministic input and certificate checks
tests/                    Fixtures, adversarial checks, exhaustive small graphs, long graphs
ui/                       Standard NanoAgent schema renderer
product/                  Marketplace copy and original directed-graph icon
pyproject.toml, uv.lock    Independent package and frozen dependency resolution
.env, .gitignore, LICENSE No required environment variables; standard MIT plugin layout
```

## Develop and run

Use Git, uv and Python 3.12+. From this plugin root:

```bash
uv sync --frozen --extra dev
uv run --frozen pytest -v
uv run --frozen ruff check .
uv run --frozen ruff format --check .
uv sync --project ../nanoagent/nanoagent
uv run --project ../nanoagent/nanoagent --frozen nanoagent plugin inspect "$PWD"
```

Create an external YAML run configuration, then use a **new** run folder:

```bash
mkdir -p ../dependency-order-analyzer-evidence
cat > ../dependency-order-analyzer-evidence/dag.yaml <<EOF_CONFIG
_ > nanoagent.cli.plugin.PluginRunConfig:
plugin: "$PWD"
task: analyze-dependencies
arguments: "$PWD/tests/fixtures/dag.json"
inputs: []
timeout: 60.0
EOF_CONFIG
uv run --project ../nanoagent/nanoagent --frozen nanoagent plugin run \
  config="$PWD/../dependency-order-analyzer-evidence/dag.yaml" \
  home="$PWD/../dependency-order-analyzer-evidence/new-dag-run"
```

Replace the argument fixture with `cyclic.json`, `self-loop.json` or `empty.json`
for the other supplied cases. Each fixture has a hand-specified `*-expected.json`
for the runtime's deterministic result. Tests also submit alternative valid
certificates to ensure the verifier does not merely compare against that result.

The separate evidence folder contains a YAML-driven `validate.py` which runs
tests, lint, frozen-lock checks, inspection, packaging, real MCP/CLI runs, and
positive/negative scripted agent submissions. It also installs the package using
NanoAgent's installer and tests the installed artifact. See its `START_HERE.md`.
Setup and clean installation can need network access for locked dependencies;
task execution itself is offline. Dependency installation does not grant network
permission to task tools. Frozen resolution pins the slimconfig Git commit.

### RUSH Lab handoff

Publish this folder as its own public GitHub repository. The repository URL and
RUSH Lab marketplace publication are not created by these local checks. When
ready, submit that repository through the installed RUSH Lab publishing flow.
For a package suitable for local installation checks:

```bash
uv run --project ../nanoagent/nanoagent --frozen nanoagent plugin pack \
  "$PWD" "$PWD/../dependency-order-analyzer-evidence/dependency-order-analyzer-v0.1.0.tar.gz"
```

After installing it in RUSH Lab, request `plan-installation` with the complete
graph, then record the actual model's output and verifier verdict for both an
acyclic and cyclic input. The scripted local agent validates orchestration and
rejection behavior; it does not measure the configured model's reasoning ability
or establish interactive desktop validation. No desktop or host source changes
are needed for this standalone plugin. The milestone report is intentionally
deferred until platform validation.

This task models precedence only: no package version constraints, optional or
conditional dependencies, downloads, resource limits, or actual installations.
It proves correctness relative to the supplied graph, including its completeness
as provided by the caller. Very large inputs remain bounded by host memory,
execution time, and the agent's context budget.
