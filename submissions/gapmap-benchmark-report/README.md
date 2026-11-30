# GapMap Benchmark Report

A NanoAgent plugin (spec `nanoagent.plugin/v0001`), with the structure of
`gapmap-venn-regions`. GapMap compares its LSH-optimized pipeline with a naive
all-pairs baseline on processing time, peak memory and token count, the first of
the abstract's three evaluation dimensions. In this plugin's task,
`benchmark-report`, the agent turns a bundled log of benchmark runs into the
summary table a paper would report. For each corpus size the table gives each
method's median metrics, LSH's speedup over the baseline, and whether LSH wins on
every metric. Every rule is deterministic and uses integer arithmetic, so each
input has exactly one correct output, and the verifier recomputes it from the
raw runs.

The plugin id is prefixed with `gapmap-` to avoid collisions on the marketplace.

## Tools

| Tool | Does | Code |
|---|---|---|
| `get_runs` | A log exactly as stored: `runs`, each `{run_id, method, corpus_size, status, wall_ms, peak_mb, tokens}`, sorted by `run_id`, failed runs included | `src/plugin/get_runs.py` |
| `pin_benchmark` | The answer key, hidden from the agent: the dataset, `min_runs`, the raw runs, and the `BenchmarkOutput` the rules give. It refuses invalid data, or a `min_runs` that is not an int from 1 to 10 | `src/plugin/pin_benchmark.py` |

Each NanoAgent tool call costs about 15 s of sandbox overhead, so the agent
gets a single tool. No tool computes medians or summaries for the agent;
otherwise the task would be trivial. The data is bundled, so the plugin reads no
network. Its tools never write, though the manifest grants the standard
`write: [workspace]`.

### Task

| Task | Input | Runner |
|---|---|---|
| `benchmark-report` | `dataset` (`small`, `standard` or `edge-cases`) and `min_runs`, an int from 1 to 10 | `agent`, with `get_runs`; reference `pin_benchmark` |

The agent makes two calls: `get_runs`, then `submit` with
`{dataset, min_runs, rows}`. Each row is
`{corpus_size, naive, lsh, speedup_pct, lsh_wins}`, and `naive` and `lsh` are each
`{runs, wall_ms, peak_mb, tokens}`.

**Nulls.** A metric that isn't reported, and a speedup that doesn't apply, are
`null`: the contract types them `int | None`. Before choosing this, I checked
that slimconfig and the MCP schema support it. slimconfig builds and checks such a
field: it accepts an int or `None`, and refuses a bool, a float or a missing key.
The MCP schema it generates is `anyOf: [integer, null]`, and the field stays
required. So the fallback the spec allowed (`sufficient: bool` with 0 in place of
null) was not needed.

### The rules

The manifest's `instructions` restate these rules:

- **B1.** Only runs with status `ok` count. Failed runs are ignored entirely.
- **B2.** Group the ok runs by `(corpus_size, method)`. A group's `runs` is its
  number of ok runs, possibly 0. A group is sufficient if `runs >= min_runs`.
- **B3.** For a sufficient group, each metric's median is the lower median: sort
  that metric's values ascending and take the value at index `(n - 1) // 2`, so
  `[3, 5, 8, 9]` gives 5. Each metric is sorted separately. For a group that
  isn't sufficient, `wall_ms`, `peak_mb` and `tokens` are null.
- **B4.** `speedup_pct` is `(200 * naive + lsh) // (2 * lsh)`, where `naive` and
  `lsh` are the two median `wall_ms`. This is 100 × naive ÷ lsh, rounded half up
  in integers. It is null unless both groups are sufficient. Below 100 means LSH
  was slower.
- **B5.** `lsh_wins` is true only if both groups are sufficient and LSH's median
  is strictly lower than the baseline's on all three metrics. A tie on any metric
  makes it false.
- **B6.** There is one row per corpus size that appears anywhere in the log,
  including sizes whose runs all failed. Rows are sorted by `corpus_size`
  ascending.

`src/plugin/rules.py` implements them in standard-library code with integer
arithmetic only (a test checks for float literals, `float` and `/`).
`verifier/rules.py` is a byte-for-byte copy. The test oracle, `tests/oracle.py`,
works differently: it computes medians with `statistics.median_low`, and the
speedup as an exact `fractions.Fraction` with explicit half-up rounding.

### Datasets

Each dataset is `src/plugin/data/<dataset>/runs.json`, `{runs: [...]}`. Every
run has a unique `run_id` (sorted), a `method` of `naive` or `lsh`, a `status` of
`ok` or `failed`, and positive ints for `corpus_size`, `wall_ms`, `peak_mb` and
`tokens`. In every log the corpus sizes are interleaved, not sorted.
`rules.runs_problem` reports what is wrong with a log and `datasets.py` raises
it. This covers unknown methods or statuses, non-positive or non-integer values,
bools passed as ints, and duplicate or unsorted ids.

| Dataset | Runs | Sizes | Contents |
|---|---|---|---|
| `small` | 10 | 500, 1000 | All runs ok, LSH wins at both sizes; the 1000 groups have 2 runs each |
| `standard` | 20 | 1000, 5000, 20000 | Realistic numbers: baseline time grows quadratically, LSH's about linearly; a failed baseline run at 5000 and at 20000 |
| `edge-cases` | 20 | 1000, 2000, 4000, 8000 | Every boundary case below |

**Size limit.** Each dataset has at most 24 runs and 4 corpus sizes, and
`tests/test_tools.py` enforces this. The agent writes every group's sorted values
and medians in its reasoning, and the hosted model caps each reply at about 2,000
tokens.

### Verifier

`verify_task` checks 6 constraints, in order, and lists each one in
`details.constraints` as `{id, constraint, ok, expected, actual, message}`:

| Id | Holds when | On failure |
|---|---|---|
| `answer-key` | The pin is for this task's dataset and `min_runs`, its raw runs are well formed, and its expected output equals the rules applied to those runs | score 0 |
| `task-input` | The dataset is known, and `min_runs` is an int from 1 to 10 (a bool is refused) | score 0 |
| `echo` | The output's `dataset` and `min_runs` equal the task's | score 0 |
| `form` | Rows are sorted by `corpus_size`, with no duplicates, and every size is in the log. Every int is a non-negative int, not a bool. Each method's three metrics are all null or all present. `speedup_pct` is null, and `lsh_wins` false, whenever a method's metrics are null | score 0 |
| `sizes` | The set of row sizes equals the set of sizes in the log; the message names missing and extra sizes | score 0 |
| `summary-exact` | Every row's 10 graded fields equal the rules' on the pinned raw runs | partial credit |

The 10 graded fields of a row are `naive.runs`, `naive.wall_ms`,
`naive.peak_mb`, `naive.tokens`, the same four for `lsh`, `speedup_pct` and
`lsh_wins`. The score is the number of correct fields over 10 × the number of
expected rows, so one wrong field among 3 rows scores 29/30. A null never
matches a value. The output is valid only if every field is correct. The message
names up to 5 wrong fields, as in
`size 2000: speedup_pct expected 503, submitted 502`. `details` also carries
`matched_fields`, `total_fields` and `mismatches`, a list of
`{corpus_size, field, expected, submitted}`.

`verify_input` checks the shapes of the task input and the `get_runs` input.
`verify_output` checks the `get_runs` output (at least one run, well formed) and
the pin.

Some malformed outputs can't reach the verifier. slimconfig refuses a bool or
a float in an int field, and a missing field, when the output is built, and the
MCP `submit` schema marks every field required. The verifier rejects a bool
anyway, in case an output is built by hand.

## Suggested queries

The RUSH Lab runs use these: all three datasets, each with `min_runs` 1 and 3.
Each answer below was checked against the oracle.

| Dataset | min_runs | Rows (size: speedup_pct, lsh_wins) |
|---|---|---|
| `small` | 1 | 500: 297, true; 1000: 576, true |
| `small` | 3 | 500: 297, true; 1000: null, false (both groups have 2 runs) |
| `standard` | 1 | 1000: 307, true; 5000: 1644, true; 20000: 6216, true |
| `standard` | 3 | 1000: 307, true; 5000: 1644, true; 20000: null, false (the baseline has 2 ok runs) |
| `edge-cases` | 1 | 1000: 90, false; 2000: 503, false; 4000: null, false; 8000: null, false |
| `edge-cases` | 3 | 1000: null, false; 2000: 503, false; 4000: null, false; 8000: null, false |

## Edge-case coverage

The `edge-cases` log, worked out by hand in `tests/test_verifier.py`:

| Size | naive ok runs | lsh ok runs | Medians (wall, peak, tokens) at min_runs 1 |
|---|---|---|---|
| 1000 | R05, R10, R16 | R02, R14 | naive 900, 340, 5200; lsh 1000, 300, 4700 |
| 2000 | R01, R13, R19 (R08 failed) | R06, R11, R17 | naive 2010, 700, 12000; lsh 400, 450, 12000 |
| 4000 | none (R07, R18 failed) | R04, R12, R20 | naive null; lsh 800, 600, 23000 |
| 8000 | none (R03, R15 failed) | none (R09 failed) | both null |

| Boundary case | Where | Shown by |
|---|---|---|
| A failed run that would change a median if counted | R08 at 2000 (wall 1500): counted, the baseline's median wall becomes 1990 and the speedup 498 | min_runs 1 and 3 |
| An even group whose lower median isn't the average | lsh at 1000, R02 and R14: wall [1000, 1300] gives 1000, not 1150 | min_runs 1 |
| An odd group | naive at 1000, and every group at 2000 and 4000, have 3 runs | min_runs 1 and 3 |
| Every run failed at a size | 8000: both methods runs 0, null metrics, speedup null | min_runs 1 and 3 |
| Only one method has ok runs | 4000: naive runs 0 (both failed), lsh 3 | min_runs 1 and 3 |
| 3 ok runs beside 2, split by min_runs 3 | 1000: naive 3 (kept), lsh 2 (null at min_runs 3) | min_runs 1 against 3 |
| A tie on one metric | 2000: tokens 12000 for both; LSH wins time and memory, yet `lsh_wins` is false | min_runs 1 and 3 |
| LSH slower | 1000: naive 900 ms, lsh 1000 ms, speedup 90 | min_runs 1 |
| An exact .5 rounding | 2000: 100 × 2010 ÷ 400 = 502.5, which rounds to 503 (rounding down gives 502) | min_runs 1 and 3 |
| Corpus sizes out of order in the log | First appearances: 2000 (R01), 1000 (R02), 8000 (R03), 4000 (R04) | every query |
| Medians from different runs | naive at 1000: wall from R10, peak from R16, tokens from R05; lsh at 2000: R06, R11, R17 | min_runs 1 and 3 |

## Limitations

- **The measurements are bundled, not measured live.** The logs are fixed
  examples with realistic numbers, so the task tests summarizing a benchmark,
  not running one. Real numbers would come from running GapMap's pipelines.
- **The lower median is a convention.** For an even number of runs it takes the
  lower middle value. The usual median averages the two middle values, which
  gives 1150 rather than 1000 for lsh at 1000 in `edge-cases`. The lower median
  keeps every value a measured int.
- **Integer scale.** Every measurement is a whole ms, MB or token, and
  `speedup_pct` is a whole percent, rounded half up. A finer speedup, or
  sub-millisecond timings, would need a different scale.
- **The size limit.** At most 24 runs and 4 corpus sizes per log, because the
  agent's replies are capped at about 2,000 tokens. Larger benchmarks would need
  to be summarized in chunks, or by a tool.
- **Speedup uses only wall time.** Memory and tokens count toward `lsh_wins` but
  have no ratio of their own.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (no hosts; the workspace), tools, the task and its instructions
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml   # the logs ship as package data
├── uv.lock
├── .gitignore
├── .env             # needed environment variable names (none here)
├── src/plugin/      # the MCP server (__main__.py); one module per tool (get_runs.py, pin_benchmark.py), each
│                    #   (input, workspace) -> output; the rules (rules.py); the bundled logs (data/) and
│                    #   their loading (datasets.py)
├── tests/           # the verdict (test_verifier.py), the rules, the tools and server, an independent oracle
├── ui/              # renderers.js exports {}, so every output is drawn from its JSON Schema
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier: one module per tool, the task's 6 constraints in task.py
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```
