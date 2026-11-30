# GapMap Rater Agreement

A NanoAgent plugin (spec `nanoagent.plugin/v0001`), with the structure of
`gapmap-benchmark-report`. GapMap's abstract evaluates the research gaps it
proposes through human expert evaluation: several experts label each gap, for
example as `novel`, `partly_novel` or `not_novel`. Before those labels can serve
as ground truth, you have to know how much the experts agree beyond chance. In
this plugin's task, `rater-agreement`, the agent takes a bundled ratings table and
a chosen set of raters. It reports Fleiss' kappa as an exact fraction, the
per-label vote totals kappa is built from, each gap's majority label, and whether
each gap was unanimous. Every rule is deterministic and uses integer arithmetic,
so each input has exactly one correct output, and the verifier recomputes it from
the raw ratings.

**The ratings are synthetic fixtures.** No real experts rated these gaps. The
tables are designed to cover the boundary cases of the rules, and their gap pairs
are there for context only.

The plugin id is prefixed with `gapmap-` to avoid collisions on the marketplace.

## Tools

| Tool | Does | Code |
|---|---|---|
| `get_ratings` | A table exactly as stored: `labels` in their fixed order, `raters` sorted, and `gaps` `{gap_id, pair, ratings}` sorted by `gap_id`, where `ratings` maps a rater to a label and may omit raters | `src/plugin/get_ratings.py` |
| `pin_agreement` | The answer key, hidden from the agent: the dataset, the selected raters, the raw labels, rater list and gaps, and the `AgreementOutput` the rules give. It refuses invalid data, or a selection of fewer than 2 raters, unsorted, repeated or naming an unknown rater | `src/plugin/pin_agreement.py` |

Each NanoAgent tool call costs about 15 s of sandbox overhead, so the agent
gets a single tool. No tool computes agreement, counts or majorities for the
agent; otherwise the task would be trivial. The data is bundled, so the plugin
reads no network. Its tools never write, though the manifest grants the standard
`write: [workspace]`.

### Task

| Task | Input | Runner |
|---|---|---|
| `rater-agreement` | `dataset` (`small`, `standard` or `edge-cases`) and `raters`: at least 2 distinct raters of the table, sorted ascending | `agent`, with `get_ratings`; reference `pin_agreement` |

The agent makes two calls: `get_ratings`, then `submit` with
`{dataset, raters, complete_gaps, label_totals, kappa, gaps}`.
`label_totals` is `[{label, votes}]` in the table's labels order, `kappa` is
`{numerator, denominator}` or null, and `gaps` is
`[{gap_id, majority, unanimous}]` for every gap.

**Nulls.** `kappa` is typed `Kappa | None` and `majority` `str | None`. Before
choosing this, I checked that slimconfig and the MCP schema support an optional
nested class. slimconfig builds `null` or a full `{numerator, denominator}`, and
refuses a partial kappa or a non-object. The MCP schema it generates is
`anyOf: [object, null]`, and the field stays required. So the fallback the spec
allowed (`kappa_defined: bool` with 0/1) was not needed. `ratings` is a
`dict[str, str]`, which slimconfig also checks value by value.

### The rules

The manifest's `instructions` restate these rules:

- **G1.** Only ratings from the selected raters count. All others are ignored.
- **G2.** A gap is complete if every selected rater rated it. N is the number of
  complete gaps, n the number of selected raters, and M = N × n.
- **G3.** Over the complete gaps only: count each gap's votes per label; S is the
  sum of those counts squared; `label_totals[j]` is label j's total votes, in the
  table's labels order (an unused label gets 0); T is the sum of the totals
  squared.
- **G4.** kappa = (M·(S − M) − (n − 1)·T) / ((n − 1)·(M² − T)), reduced to lowest
  terms with a positive denominator and the sign on the numerator. kappa is null
  if M² = T, which happens when N = 0 or every vote on the complete gaps went to
  one label. This is algebraically the textbook Fleiss' kappa,
  (P̄ − Pₑ)/(1 − Pₑ). It can be negative, and it is 1 when agreement is perfect and
  more than one label is used.
- **G5.** For every gap, complete or not: `majority` is the label with strictly
  more selected votes than any other, or null on a tie or with no selected vote.
  `unanimous` is true only if the gap is complete and every selected rater gave
  the same label.
- **G6.** Gaps are listed by `gap_id`.

`src/plugin/rules.py` implements them in standard-library code with integers
only, reducing with `math.gcd` (a test checks for float literals, `float`,
`Fraction` and `/`). `verifier/rules.py` is a byte-for-byte copy. The test oracle,
`tests/oracle.py`, works differently: it uses the textbook definition in exact
`fractions.Fraction`s (P̄ as the mean per-gap agreement, Pₑ as the sum of squared
label proportions), and `collections.Counter` for the majority.

### Datasets

Each dataset is `src/plugin/data/<dataset>/ratings.json`,
`{labels, raters, gaps}`. Labels are 2 or 3 unique strings in a fixed order;
raters are unique and sorted; gap ids are unique and sorted; every rating names a
known rater and a known label. `rules.ratings_problem` reports what is wrong with
a table and `datasets.py` raises it. This covers unknown raters or labels,
duplicates, ordering, and too few labels (an empty list included).

| Dataset | Gaps | Raters | Labels | Contents |
|---|---|---|---|---|
| `small` | 6 | 3 | `novel`, `not_novel` | Simple cases, no missing ratings |
| `standard` | 10 | 4 | `novel`, `partly_novel`, `not_novel` | Realistic gap pairs (`retrieval augmented generation` × `low resource languages`, …), moderate agreement, 2 missing ratings |
| `edge-cases` | 10 | 4 | `novel`, `partly_novel`, `not_novel` | Every boundary case below |

**Size limit.** Each dataset has at most 10 gaps, 4 raters and 3 labels, and
`tests/test_tools.py` enforces this. The agent writes every complete gap's vote
counts, the sums and every majority in its reasoning, and the hosted model caps
each reply at about 2,000 tokens.

### Verifier

`verify_task` checks 6 constraints, in order, and lists each one in
`details.constraints` as `{id, constraint, ok, expected, actual, message}`:

| Id | Holds when | On failure |
|---|---|---|
| `answer-key` | The pin is for this task's dataset and raters, its raw table is well formed, the selection is valid, and its expected output equals the rules applied to the table | score 0 |
| `task-input` | The dataset is known, and `raters` are at least 2, distinct, sorted, and all raters of the table | score 0 |
| `echo` | The output's `dataset` and `raters` equal the task's | score 0 |
| `form` | `label_totals` lists exactly the table's labels, in order. `complete_gaps` and every `votes` are non-negative ints, not bools. `kappa` is null, or has a positive denominator. Every non-null majority is a label. A unanimous gap has a majority | score 0 |
| `gaps` | Every table gap appears exactly once, none unknown, sorted by `gap_id` | score 0 |
| `agreement-exact` | Every graded field equals the rules' on the pinned raw table | partial credit |

The graded fields are `complete_gaps` (1), each label's votes (one each),
`kappa` as a whole (1), and each gap's `majority` and `unanimous` (2 per gap): 25
fields on `standard` and `edge-cases`, 16 on `small`. The score is the share of
correct fields. A null never matches a value. The output is valid only if every
field is correct. The message names up to 5 wrong fields, as in
`kappa expected -1/7, submitted 1/3` or
`G06 majority expected null, submitted novel`. `details` also carries
`matched_fields`, `total_fields` and `mismatches`, a list of
`{field, expected, submitted}`.

**Lowest terms is graded, not gated.** An unreduced kappa such as -24/168 has
the right value but the wrong presentation. Scoring it 0, like a garbage answer,
would overstate the mistake. So it fails only the kappa field (24/25 on
`edge-cases`), and the message says `kappa not reduced: -24/168 = -1/7`. An
unreduced fraction of a different value is reported as an ordinary wrong kappa.
The structural parts of `form` (int parts, a positive denominator, a majority on
every unanimous gap) stay a gate: an output that breaks them isn't a
well-formed answer at all.

`verify_input` checks the shapes of the task input and the `get_ratings` input:
a known dataset, and at least 2 distinct raters sorted ascending, which needs no
data. Whether the raters belong to the table is checked in `verify_task`.
`verify_output` checks the `get_ratings` output (at least one gap, well formed)
and the pin.

## Suggested queries

The RUSH Lab runs use these: for each dataset, all raters, then one subset. Each
answer was checked against the oracle.

| Dataset | Raters | Complete gaps | label_totals | Expected kappa |
|---|---|---|---|---|
| `small` | R1, R2, R3 | 6 | novel 11, not_novel 7 | 23/77 |
| `small` | R1, R2 | 6 | novel 7, not_novel 5 | 23/35 |
| `standard` | R1, R2, R3, R4 | 8 | novel 13, partly_novel 11, not_novel 8 | 35/67 |
| `standard` | R1, R2, R3 | 9 | novel 13, partly_novel 8, not_novel 6 | 19/46 |
| `edge-cases` | R1, R2, R3, R4 | 4 | novel 14, partly_novel 0, not_novel 2 | -1/7 |
| `edge-cases` | R2, R4 | 7 | novel 7, partly_novel 0, not_novel 7 | 1/7 |

The `edge-cases` all-raters kappa is negative although R1, R2 and R3 agree on
every complete gap. Almost every vote is `novel`, so chance agreement is high and
R4's two dissents push kappa below 0. This is the well-known prevalence effect.
It can't be avoided here: the table has a 1-1-1 tie and selections with kappa
exactly 1 and kappa null. Those cases force three raters to give one label on
every gap that all four rated, and kappa over such gaps is always null or
negative.

## Edge-case coverage

The `edge-cases` table, worked out by hand in `tests/test_verifier.py` (`-` is
a missing rating):

| Gap | R1 | R2 | R3 | R4 | All raters: majority, unanimous | R2, R4: majority, unanimous |
|---|---|---|---|---|---|---|
| G01 | novel | novel | novel | novel | novel, true | novel, true |
| G02 | novel | novel | novel | not_novel | novel, false | null (1-1), false |
| G03 | novel | novel | novel | novel | novel, true | novel, true |
| G04 | novel | novel | novel | not_novel | novel, false | null (1-1), false |
| G05 | not_novel | not_novel | - | not_novel | not_novel, false | not_novel, true |
| G06 | novel | - | partly_novel | not_novel | null (1-1-1), false | not_novel, false |
| G07 | - | - | novel | not_novel | null (1-1), false | not_novel, false |
| G08 | novel | - | novel | - | novel, false | null (no rating), false |
| G09 | not_novel | not_novel | - | novel | not_novel, false | null (1-1), false |
| G10 | not_novel | not_novel | - | not_novel | not_novel, false | not_novel, true |

| Boundary case | Where | Shown by |
|---|---|---|
| A missing rating: out of kappa, still a majority | G09 (R3 missing): not_novel 2 to 1 | all raters |
| An incomplete gap whose present ratings agree: majority set, not unanimous | G05, G08, G10 | all raters |
| A gap no selected rater rated: majority null | G08 under R2, R4 | R2, R4 |
| A three-way 1-1-1 tie | G06 | all raters |
| A two-way tie among the present ratings | G07 (1-1, R1 and R2 missing); 1-1 with one rating missing under R1, R3, R4 | all raters; test-only |
| A unanimous gap | G01, G03 | all raters |
| A label never used on the complete gaps | `partly_novel`: total 0, though G06 (incomplete) uses it | both queries |
| A kappa whose raw fraction needs reducing | -24/168 → -1/7; 14/98 → 1/7 | both queries |
| Every complete vote one label: kappa null | R2, R3: 4 complete gaps, all `novel` | test-only |
| Negative kappa from systematic disagreement | R3, R4: -3/13 | test-only (and all raters, -1/7) |
| kappa exactly 1 with two labels used | R1, R2: they agree on all 7 complete gaps, `novel` and `not_novel` | test-only |
| A 2-rater selection (n − 1 = 1) | R2, R4 | R2, R4 |
| A selection that changes which gaps are complete | R2, R4: 7 complete gaps (G05, G09, G10 join) against 4 | R2, R4 |

## Limitations

- **The ratings are synthetic fixtures.** They were written to cover the rules'
  boundary cases, not collected from real experts, so the kappas say nothing
  about GapMap's actual gaps.
- **Incomplete gaps are dropped from kappa** (listwise deletion). With heavily
  missing data N shrinks quickly, and kappa can rest on few gaps or become null.
  Majorities still use every present rating.
- **kappa is an exact fraction, not a decimal.** It is exact and easy to
  verify, but a reader has to divide to get the familiar 0.0–1.0 scale.
- **Ties produce no majority.** A tied gap gets `null` rather than a label
  chosen by order or chance, so such gaps carry no ground truth.
- **The size limit.** At most 10 gaps, 4 raters and 3 labels per table, because
  the agent's replies are capped at about 2,000 tokens.
- **Nominal labels only.** Fleiss' kappa treats `partly_novel` as just another
  category. It ignores that `partly_novel` sits between the other two, so a
  `novel`/`partly_novel` disagreement counts as much as `novel`/`not_novel`. A
  weighted kappa or Krippendorff's alpha would account for the order.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions (no hosts; the workspace), tools, the task and its instructions
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml   # the tables ship as package data
├── uv.lock
├── .gitignore
├── .env             # needed environment variable names (none here)
├── src/plugin/      # the MCP server (__main__.py); one module per tool (get_ratings.py, pin_agreement.py), each
│                    #   (input, workspace) -> output; the rules (rules.py); the bundled tables (data/) and
│                    #   their loading (datasets.py)
├── tests/           # the verdict (test_verifier.py), the rules, the tools and server, an independent Fraction oracle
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
