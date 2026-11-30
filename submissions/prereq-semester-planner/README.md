# Prereq Semester Planner

A `nanoagent.plugin/v0001` plugin, made from the structure of NanoAgent's
reference plugin, [arxiv-source](https://github.com/zeyuyang8/arxiv-source).
It plans a list of courses into semesters so every prerequisite comes first and
no semester goes over a credit cap.

## Tools

| Tool | Does | Code |
|---|---|---|
| `check_catalog` | Names what keeps a catalog from being planned under the cap: an unknown prerequisite, a course over the cap, or a cycle, and the courses it blames | `src/plugin/check_catalog.py` |
| `ready_courses` | Lists the courses not yet done whose prerequisites are all done, in catalog order | `src/plugin/ready.py` |
| `check_plan` | Reports a plan's credits per semester and every unknown, repeated, missing or early course, empty semester and semester over the cap | `src/plugin/check_plan.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `check-catalog` | Checks whether a course list can be planned | `tool`, with `check_catalog` |
| `check-plan` | Checks a semester plan | `tool`, with `check_plan` |
| `plan-semesters` | Plans the courses into semesters, or names what blocks a plan | `agent`, with `check_catalog`, `ready_courses` and `check_plan` |

The rules:

- A course must be in a later semester than each of its prerequisites, every
  course appears exactly once, no semester is empty and none holds more than
  `max_credits`.
- A catalog with a blocker has no plan. The first blocker that applies wins:
  an unknown prerequisite, then a course over the cap, then a cycle. A cycle
  blames every course that can never be taken, including those that only wait
  on one.
- The fewest semesters under a cap is hard to find in general, so a plan
  passes when it is valid and no longer than the greedy plan: each semester,
  every course whose prerequisites are done, in catalog order, while it fits.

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
├── .env             # environment variable NAMEs this plugin needs (none)
├── src/plugin/      # the MCP server: __main__.py, its IMPLEMENTATIONS, and one module per tool
├── tests/           # the tools' tests and the verifier's
├── ui/              # outputs are drawn from their JSON Schema
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package
```

The tools find cycles with Kahn's algorithm. `verifier/` finds them by passing
over the catalog until no pass adds a course, and builds the greedy plan
itself, so its verdict does not rest on the tools' code. For `plan-semesters`
it checks the blocker when there is one, and otherwise that the plan has no
problem of any kind and is no longer than the greedy plan.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
```

The plugin needs no network and no environment variables.
