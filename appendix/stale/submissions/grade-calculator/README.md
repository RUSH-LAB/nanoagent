# Grade Calculator

A `nanoagent.plugin/v0001` plugin that turns a syllabus and a gradebook into every
student's final percentage and letter grade, and checks the result with a
deterministic verifier. No network: everything is read from files in the workspace.

## Tools

| Name | Kind | Does | Code |
|---|---|---|---|
| `read_syllabus` | tool | Reads a syllabus: categories and weights, the drop-lowest rule, the late penalty and the letter cutoffs | `src/plugin/grading.py` |
| `score_students` | tool | Every student's percentage in each category, after late penalties and drops, cut to 6 decimals; leaves a receipt | `src/plugin/grading.py` |
| `report_grades` | tool | Merges the grades it is given into this run's report and returns the merged report | `src/plugin/report.py` |
| `grade_all` | tool | Grades a whole gradebook end to end from the same cut category values | `src/plugin/grading.py` |
| `class_statistics` | tool | The mean, median, highest and lowest final percentage across the class | `src/plugin/grading.py` |
| `letter_on_standard_scale` | tool | The letter a percentage earns on the common 90/80/70/60 scale | `src/plugin/scale.py` |
| `final-grades` | task | Reports every student's final percentage and letter: runner `agent`, reference `grade_all` | `verifier/task.py` |
| `read-syllabus` | task | States a syllabus's weights, rules and cutoffs: runner `tool` | `verifier/tools.py` |

`class_statistics` and `letter_on_standard_scale` are honest about what they do and
are not what the `final-grades` task needs. The standard scale is the one to watch:
a syllabus sets its own cutoffs and they are often not 90/80/70/60, so a letter
taken from that tool fails the verdict whenever the course disagrees with it.

## The rules

A syllabus is JSON:

```json
{
 "course": "COMP 480",
 "categories": [{"name": "quiz", "weight": "30", "drop_lowest": 1}],
 "late_points_per_day": "10",
 "late_points_max": "30",
 "cutoffs": {"A": "90", "B": "80", "C": "70", "D": "60"}
}
```

Every number is a decimal string, so no value is ever a float. The categories'
weights total 100, and the cutoffs fall strictly from A to D; anything below D is F.

1. An item's percentage is `100 x earned / possible`. An item with `earned: null`
   is ungraded and earns 0.
2. **The late penalty is in percentage points, not a share of the score.** An item
   `days_late` days late loses `late_points_per_day x days_late` percentage points,
   at most `late_points_max`, and never falls below 0. A 100% item three days late
   at 10 points a day scores 70, not 72.9.
3. The lowest `drop_lowest` items of a category go after that, by their percentage
   once the penalty is applied. The last item of a category is never dropped.
4. A category's percentage is the mean of the items it keeps, **cut toward zero to
   6 decimals**, never rounded.
5. A student's final percentage is the weighted mean of those cut values, rounded
   to 2 decimals **half up, ties away from zero**. Building it from the cut values
   is what the rules say, and it can differ from the exact total: see
   `tests/fixtures/gradebook_truncation.json`, where the exact total is 89.995 (an
   A) and the rules give 89.99 (a B).
6. The letter is what the **rounded** percentage earns: the highest cutoff it
   reaches, where reaching a cutoff exactly earns that letter.
7. A student with no item at all in some category is incomplete: no percentage and
   no letter, just their name under `incomplete`.

## The verdict

`verify_task` decides a `final-grades` submission on 13 constraints, in order. A
failure among the first 9 scores 0; past them the score is the share of students
whose row is exactly right.

| # | Constraint | Holds when |
|---|---|---|
| 1 | `answer-key` | The answer key graded this task's files |
| 2 | `sources` | The syllabus and the gradebook are well formed |
| 3 | `answer-key-right` | The answer key follows the rules |
| 4 | `this-run` | The report names a run of this workspace |
| 5 | `scored` | score_students read this task's files in this run |
| 6 | `report-saved` | report_grades saved this run's report for this task |
| 7 | `submitted-task` | The submitted report is for this task |
| 8 | `submitted-shape` | The submitted report is well formed |
| 9 | `submitted-as-saved` | The submitted report equals the saved report |
| 10 | `all-students` | Every student in the gradebook is reported exactly once |
| 11 | `percent-exact` | Each percentage is the weighted total, rounded half up to 2 decimals |
| 12 | `letter-exact` | Each letter is what the rounded percentage earns |
| 13 | `incomplete-exact` | Exactly the students a category has no item for are reported incomplete |

The verifier never runs a model. It reads the syllabus and the gradebook itself, in
`verifier/rules.py`, which shares no code with the plugin, so a tool and the check
of that tool cannot be wrong in the same way.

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
├── src/plugin/      # the MCP server: __main__.py, its IMPLEMENTATIONS, and the plugin's own modules
├── tests/           # the suite, with its synthetic syllabi and gradebooks under fixtures/
├── ui/              # how the page draws the outputs: renderers.js and renderers.css
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package
```

`contract.py` is the one place a value's shape is declared. Its `Output` classes are
the JSON Schemas the server offers and the agent sees, and every input and output is
built into its class on the way in and out. A tool that fails raises; NanoAgent sees
an MCP error.

Every student in `tests/fixtures/` is invented, and each one is there to land on a
particular boundary: exactly on a cutoff, a hundredth below it, an exact rounding
tie, a dropped ungraded item, a late penalty that floors at 0, a late penalty that
stops at the maximum, a category with one item and a drop rule, and a student with
no exam at all.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

Publishing checks every plugin rule: push the plugin to a public GitHub repository
and submit its URL on RUSH Lab.
