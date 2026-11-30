# Course Schedule Builder

A NanoAgent plugin with a verifiable planning task: given the courses a student wants, the courses they have
passed and a credit limit, pick one section of every wanted course so that the schedule follows the rules.

A schedule is valid when:

1. it has exactly one section of every wanted course, and nothing else;
2. no two sections meet on a shared day at overlapping times (back-to-back, such as 10:50 and 10:50, is fine);
3. every course's prerequisites are among the completed courses, and no wanted course is already completed;
4. the total credits are at most the limit (inclusive).

Many schedules can be valid, so the verifier never compares against one answer: it checks the submitted
schedule against every rule, using the reference tool's facts about the sections. When no schedule can be
valid, the only right answer is `found: false`.

The catalog is a fixed snapshot bundled with the plugin (`src/plugin/data/catalog.json`), modelled on
first- and second-year Rice courses, with sections arranged to create clashes, back-to-back sections, single
sections that cannot avoid each other, and prerequisite chains.

## Tools

| Tool | Does | Code |
|---|---|---|
| `list_sections` | Lists a course's title, credits, prerequisites and sections | `src/plugin/schedule.py` |
| `check_schedule` | Checks a set of sections against every rule and lists each problem | `src/plugin/schedule.py` |
| `schedule_facts` | The wanted courses' sections, the blocked courses and whether any schedule fits: the reference, run out of the agent's sight | `src/plugin/schedule.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `list-sections` | Shows a course's sections | `tool`, with `list_sections` |
| `build-schedule` | Picks one section of every wanted course that fits the rules | `agent`, with `list_sections` and `check_schedule`; reference `schedule_facts` |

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
├── src/plugin/      # the MCP server, the tools (schedule.py) and the bundled data/catalog.json
├── tests/           # test_verifier.py: correct, wrong, missing, malformed and boundary cases
├── ui/              # renderers.js: outputs drawn from their JSON Schema
├── product/         # product.yaml and icon.svg
└── verifier/        # deterministic verifier: schedule.py, on contract instances, standard library only
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

The plugin needs no network and no environment variables.
