# Gap Backtest

A NanoAgent plugin with one checkable job: backtest research gaps in a bundled corpus of ACL Anthology papers.
A gap is a pair of concepts that are each well studied and close in meaning, but rarely studied together. The
agent finds the gaps that existed by a cutoff year, using only papers up to that year, then finds which of them
were studied together at least `min_growth` times in the years after: GapMap's predictive validation, made
exact. The tools never know the cutoff year, so choosing the year range of each stage, and carrying the gap set
from one tool to the next, is the agent's job. The plugin is a standard MCP server over stdio; NanoAgent owns its
launch command, environment, input and output checks and lifecycle.

## Tools

| Tool | Does | Code |
|---|---|---|
| `describe_corpus` | Gives a corpus's first and last year, its papers per year and its concept count | `src/plugin/describe.py` |
| `find_gaps` | Finds every gap in one year range, saves it as a gap set in `gaps/<gap_set_id>.json`, and returns the `gap_set_id`, the range, the related pair count, the gap count and the gaps with their intersection and union sizes in the range | `src/plugin/gaps.py` |
| `count_cooccurrence` | For every pair of a saved gap set, counts the papers of one year range that mention both concepts, and saves the counts in `counts/<gap_set_id>.<first_year>-<last_year>.json` | `src/plugin/count.py` |
| `exact_emerged_gaps` | Computes the gaps at the cutoff with their sizes, their counts after it and the emerged gaps: the task's reference, which the model never sees | `src/plugin/exact.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `find-emerged-gaps` | Counts the gaps that existed by a cutoff year and lists those studied together at least `min_growth` times after it | `agent`, with `describe_corpus`, `find_gaps` and `count_cooccurrence`; reference `exact_emerged_gaps` |

The task input is a `dataset`, `cutoff_year`, `min_papers`, `threshold` (a cosine), `max_jaccard` and
`min_growth`. Decimals are strings in (0, 1] with at most 3 decimal places, such as `"0.70"`, compared as
fractions. The output is `gaps_at_cutoff`, the number of gaps by the cutoff, and `emerged`, the emerged gaps,
each as two concept names.

### The exact rules

`src/plugin/rule.py` and `verifier/rule.py` hold the same file, word for word, in integers and fractions. They
are plugin 3's rules, applied to a year range: from `first_year` to `last_year` inclusive, a concept's paper set
is its papers published in those years.

- **Frequent in a range**: at least `min_papers` of the concept's papers fall in the range.
- **Similar**: two integer embeddings with dot product `d` and squared lengths `n_u`, `n_v` are similar when
  `d ≥ 0` and `d² ≥ threshold² · n_u · n_v` (plugin 1's cosine rule).
- **Nested**: one concept's normalized phrase occurs as whole tokens in the other's (`translation`,
  `machine translation`). Normalizing lowercases, maps every character outside `a-z0-9` to a space, and drops
  a final `s` from tokens longer than 3 characters not ending in `ss`, `us` or `is` (plugin 2's rule).
- **Gap in a range**: two distinct concepts, both frequent in the range, similar and not nested, whose paper
  sets in the range have Jaccard `|A ∩ B| / |A ∪ B|` at most `max_jaccard`.
- **Co-occurrence in a range**: the number of papers in the range that mention both concepts.
- **Emerged gap**: a gap in the range from the corpus's first year to `cutoff_year` (the before stage, which
  holds the cutoff year) whose co-occurrence from `cutoff_year + 1` to the corpus's last year (the after stage)
  is at least `min_growth`. When `cutoff_year` is the last year, the after stage is empty and no gap emerged.

`find_gaps` and `count_cooccurrence` accept any range within the corpus, including ranges that are wrong for
the task: they do not decide which range is right. `find_gaps` refuses a year outside the corpus and
`first_year > last_year`. `count_cooccurrence` also accepts the empty range after the last year,
`first_year` = last year + 1 with `last_year` = last year, and counts 0 for every pair; it refuses every other
reversed range. The `gap_set_id` is fixed by all of `find_gaps`' inputs, for example
`acl-full-2016-2020-m15-t0.700-j0.010`, with decimals written by value. Every refused call says what was wrong
and which values are valid.

### Verification

`verify_task` checks, in order, and the first failure decides:

1. Malformed: every pair names two distinct concepts of the dataset, no pair is submitted twice, counting
   `(a, b)` and `(b, a)` as one, and `gaps_at_cutoff` is at least 0.
2. Gap count: `gaps_at_cutoff` equals the reference's number of gaps from the first year to `cutoff_year`.
3. Precision: every submitted pair is an emerged gap in the reference.
4. Provenance, with the ranges: a saved `find_gaps` result covers exactly the first year to `cutoff_year`
   with the task's dataset, `min_papers`, `threshold` and `max_jaccard` (decimals by value), holds exactly the
   reference's gaps at their sizes, and has `gap_count` equal to `gaps_at_cutoff`; when anything is submitted,
   a saved `count_cooccurrence` result for that same gap set covers exactly `cutoff_year + 1` to the last year,
   matches the reference's counts, and counts every submitted pair at least `min_growth` times. Calls with
   other ranges or values are allowed and ignored. When `cutoff_year` is the last year, no count is needed.
5. Recall: every emerged gap is submitted.

The result is valid only when all five pass, with score 1.0. A failure of checks 1 to 4 scores 0. A recall
failure scores the F1 of the emerged sets, `2k / (k + n)` for `k` submitted pairs (all correct by then) and
`n` in the reference. The range check exists because the overlap mistake (an after stage starting at
`cutoff_year`) changes only 1 to 3 pairs on the instances below, so a pipeline with wrong ranges could match
the reference by chance.

### Instances

| Dataset | cutoff_year | min_papers | threshold | max_jaccard | min_growth | Related | Gaps at cutoff | Emerged |
|---|---|---|---|---|---|---|---|---|
| `acl-full` | 2020 | 15 | 0.70 | 0.01 | 3 | 59 | 29 | 10 |
| `acl-full` | 2021 | 20 | 0.70 | 0.01 | 3 | 69 | 33 | 7 |
| `acl-full` | 2024 (last year) | 20 | 0.70 | 0.01 | 3 | 140 | 83 | 0 |
| `edge-cases` | 2019 | 4 | 0.80 | 0.25 | 2 | 5 | 4 | 2 |

On each, every off-by-one choice of ranges that the tools accept changes the answer: the before stage ending at `cutoff_year - 1`
or `cutoff_year + 1`, and the after stage starting at `cutoff_year` or `cutoff_year + 2`. `edge-cases` covers
2018 to 2021 and holds, each pair on its own two axes: a gap studied together exactly `min_growth` times after
the cutoff and one `min_growth - 1` times, a concept frequent overall but below `min_papers` by the cutoff, a
gap with Jaccard exactly `max_jaccard` (and cosine exactly 0.80), a pair just above the ceiling by the cutoff
but a gap one year earlier, a gap studied together once in the cutoff year and once after it, a nested pair
and a dissimilar pair. The tests also run it at cutoff 2021, its last year.

### Data

`acl-full` comes from ACL Anthology papers of 2016 to 2024 with an abstract and at least 2 of 493 NLP keywords
in title and abstract, matched as whole phrases after the normalization above: the same papers, in the same
order, as plugin 3's `acl-full`. Each paper carries its year, and each concept its 32-dimensional integer
embedding (all-MiniLM-L6-v2, randomly projected, from plugin 1) and its sorted paper indices. The generator
(`derive_backtest.py`) lives outside this repository; only its JSON output is here. Source: ACL Anthology,
https://aclanthology.org/, CC BY 4.0; the data holds anthology ids, years and concept paper indices only, no
titles or abstracts.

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
├── src/plugin/      # the MCP server (__main__.py, its IMPLEMENTATIONS table), one module per tool,
│                    # bundle.py (corpora, gaps in a range, counts and paths), rule.py (the exact rules)
│                    # and data/ (the JSON)
├── tests/           # test_tools.py and test_verifier.py
├── ui/              # renderers.js and renderers.css: outputs are drawn from their JSON Schema
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package, one module per tool, emerged.py for the task
```

`contract.py` types every value: the server builds each call's input into its class and checks its output
against its own, and NanoAgent and the verifier get the same classes. A failing tool raises, and the MCP server
returns an error result.

`verifier/` is deterministic: it imports only the standard library and `contract`, and reads only the
workspace's `gaps/` and `counts/`. Each gap file also holds every gap's co-occurrence per corpus year, which the
model never sees, so the verifier rederives every call from the saved files: for `find_gaps`, the id from the
inputs, that every gap is sorted, not nested, within the Jaccard ceiling and possible for two frequent concepts,
and that its intersection equals its per-year counts over the range; for `count_cooccurrence`, the range, and
each pair's count as the sum of its per-year counts over the range; for `exact_emerged_gaps`, that the emerged
gaps are exactly the gaps whose later count reaches `min_growth`.

## Develop and run

```bash
uv lock
uv sync --extra dev
uv run pytest
uv run ruff check .
uv lock --check
```

NanoAgent passes the folder the plugin may write to as `NANOAGENT_WORKSPACE`; `find_gaps` writes
`gaps/<gap_set_id>.json` there and `count_cooccurrence` writes `counts/<gap_set_id>.<first_year>-<last_year>.json`.
