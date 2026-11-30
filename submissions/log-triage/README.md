# Log Triage

Each case is a short incident log in which most lines are consequences and one
is the cause. The task is to say which fault the log shows and cite the line
that shows it. The plugin is a standard MCP server over stdio; NanoAgent owns
its launch command, environment, input and output checks and lifecycle.

## Tools

| Tool | Does | Code |
|---|---|---|
| `read_log` | Returns an incident's log, one line per entry, in the order they were written | `src/plugin/triage.py` |
| `incident` | Returns an incident's fault and the lines that show it. It is `triage-log`'s reference tool, so no task lists it and the model never sees its output | `src/plugin/triage.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `triage-log` | Reads a log, names the fault it shows, and cites the line that shows it | `decide`, with `read_log`, against the `incident` reference |

This is a `decide` task: the model chooses the fault from the six-member
`Fault` enum and copies back one line of the log, and NanoAgent builds the
answer. It has three output fields on purpose — a `decide` task generates each
field separately, and a longer answer is a longer thing to be truncated.

## What makes it checkable, and what does not

Every log carries a **decoy**: lines that point at a different fault and are a
true description of what the machine saw, just not of why.

| Case | Fault | Decoy it carries |
|---|---|---|
| `night-batch` | `disk-full` | sockets timing out, because writes had stalled |
| `api-gateway` | `rate-limited` | a client retrying with an expired token, 401 three times |
| `report-worker` | `out-of-memory` | health checks timing out, because the process was already killed |
| `edge-proxy` | `bad-config` | connections refused, because the reload had failed |

Reading the lines in order and asking which one would leave the others
unexplained is the judgement, and no rule in the plugin makes it. The check
then settles two things code can settle: whether the named fault is the one
the incident records, and whether the cited line is one the log really holds
and really shows the fault.

The answer is scored in three steps: a wrong fault is 0, a right fault with a
line that is not in the log at all is 0.25, a right fault with a real but
non-diagnostic line is 0.5, and both right is 1. Citing a line that was never
written is worse than citing the wrong one.

**This is the one plugin whose answer the verifier cannot work out again.**
Which fault a log shows is a label rather than a value derived from the lines,
so there is nothing to recompute — unlike the shortest route or the median,
which the verifier re-derives from the reference's own data. What it can do,
and does, is refuse a reference that does not hold together (an empty log, a
finding that cites no line, a finding citing a line outside its own log)
before it judges anything against it.

## Layout

It has the standard plugin layout, which NanoAgent requires:

```text
.
├── nanoagent.yaml   # manifest (a slimconfig ManifestConfig): id, runtime, permissions, tools, tasks
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # needed environment variable names (none here)
├── src/plugin/      # the MCP server (__main__.py, its IMPLEMENTATIONS table), incidents.py and the tools
├── tests/           # test_verifier.py and test_incidents.py, the design's invariants
├── ui/              # how the page draws the outputs: renderers.js and renderers.css
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package: checks.py, log.py and finding.py
```

`contract.py` types every value: the server builds each call's input into its
class and checks its output against its own, and NanoAgent and the verifier
get the same classes. A failing tool raises, and the MCP server returns an
error result.

`verifier/` is deterministic and imports nothing but `contract` and its own
package. `tests/test_incidents.py` pins what the logs have to be for the task
to mean anything: every case carries a decoy, the decoy is never the answer,
the decoy line reads like the fault it is imitating, the lines said to show
the fault name it, and no such line appears twice (which would make a citation
ambiguous).

The logs are literal text rather than generated, so a run has nothing to seed
and nothing to vary.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
```

NanoAgent passes the folder the plugin may write to as `NANOAGENT_WORKSPACE`.
No tool writes to it: every incident is held in `src/plugin/incidents.py`, so a
run needs no network and no files.
