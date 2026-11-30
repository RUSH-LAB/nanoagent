# Semver Lock Solver

A `nanoagent.plugin/v0001` plugin. Its task gives an agent a small seeded package
registry and asks for the one lockfile that meets every version constraint and
ranks highest. Everything runs offline: a case is built from its seed alone.

## Tools

| Tool | Does | Code |
|---|---|---|
| `pin_registry` | The answer key: the registry and the backtracking solver's lock, hidden from the agent | `src/plugin/registry.py` |
| `read_registry` | The project's requirements and every release, without the answer | `src/plugin/registry.py` |
| `write_lockfile` | Saves the chosen versions to `locks/<seed>.json` | `src/plugin/lockfile.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `solve-lockfile` | Finds and saves the highest valid lock | `agent`, with `read_registry` and `write_lockfile`; reference `pin_registry` |

## Verification

The verifier needs no stored answer. It tries every combination of versions,
keeps the valid ones and takes the highest, and that must equal what the
backtracking solver pinned. It then reads the saved file, not just the
submission, and judges in order: `answer-key`, `seed`, `saved`, `coverage`,
`valid-lock`, `highest-lock`. A broken lock scores 0; a valid lock that is not
the highest scores 0.5 to 0.99.

## Limitations

- A lockfile saved by an earlier run with the same seed still counts if the agent
  submits it without saving again. The answer is right either way.
- Cases are small, to fit the hosted agent's step and token limits.

## Layout

```text
.
├── nanoagent.yaml   # manifest (a slimconfig ManifestConfig): id, runtime, permissions, tools, tasks
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # environment variable NAMEs this plugin needs, never values
├── src/plugin/      # the MCP server, the seeded generator and solver, and the lockfile writer
├── tests/
├── ui/              # how the page draws the outputs: renderers.js and renderers.css
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package
```

`contract.py` is the one place a value's shape is declared. Its `Output`
classes are the JSON Schemas the server offers and the agent sees, and every
input and output is built into its class on the way in and out: the server,
NanoAgent and the verifier all get typed values, never loose dicts. A tool
that fails raises; NanoAgent sees an MCP error.

To add a tool: add a `Tool` member, its input and output classes and its
`TOOLS` entry to `contract.py` (a snake_case name, classes named `...Input`
and `...Output`); write its implementation in `src/plugin/`, taking its input
and the workspace and returning its output; write its `verify_input` /
`verify_output` in `verifier/`, and tests for both. Then register it in
`src/plugin/__main__.py` (`IMPLEMENTATIONS`), `verifier/__init__.py` (`TOOLS`),
`nanoagent.yaml` (`tools`) and this README's Tools table; a task goes in its
Tasks table.

`LICENSE` stays the template's MIT license under your name, `.gitignore`
keeps its entries, and this README keeps its title and sections: NanoAgent refuses a plugin
that changes them (rule 10 of `nanoagent.plugin.manifest`). Renaming the
plugin means renaming it in `nanoagent.yaml` and this title together.

To add a task, add a `Task` member (a kebab-case id) and its `TASKS` input and
output classes to `contract.py`, and declare it in `nanoagent.yaml` with its `runner` (`tool`,
`agent` or `decide`) and a `reference` tool, or `null` if it has none. A `tool`
task's classes are its tool's; an `agent` task's agent ends by calling `submit`
with the task's output; a `decide` task's model only chooses, and every tool
argument and output field is an Enum or bool, or copied from a value of exactly
its type in the task's input or an earlier tool output. Then add the check of
its output, `verify_task(arguments, output, reference, workspace)`, to `TASKS`
in `verifier/__init__.py`. People use the plugin by chatting with its agent,
which runs its tasks and shows each output on the page (see `ui/`).

## Develop and run

```bash
uv sync --extra dev
uv run pytest
```

Publishing checks every plugin rule: push the plugin to a public GitHub
repository and run `rush publish <server> <github-url>`.
