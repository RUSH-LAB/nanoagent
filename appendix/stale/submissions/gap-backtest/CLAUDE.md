# CLAUDE.md: build the `gap-backtest` NanoAgent plugin

## Context

This is plugin 4 of 5 for the COMP 480/580 milestone "Verifiable Tasks" (due 2026-11-02). Plugins 1 to 3 are finished:

- Plugin 1, `lsh-similar-pairs` (`~/lsh-similar-pairs`): SimHash LSH, exact integer cosine rule.
- Plugin 2, `concept-cooccurrence-query` (`~/COMP580_yi10_2`): Count-Min Sketch over the shared ACL Anthology corpus.
- Plugin 3, `concept-gap-detection` (`~/COMP580_yi10_3`): MinHash, exact gap rule (frequent, similar, not nested, Jaccard at most a ceiling).

Goal: an original task that **backtests research gaps**: detect the gaps that existed by a cutoff year, using only papers up to that year, then find which of them were studied together at least r times in the years after. This is GapMap's predictive validation, made exact.

**This plugin is deliberately lighter than 1 to 3.** There is no sketch and no budget. The model's judgment lies in building the two-stage pipeline correctly: choosing the right year ranges for each stage and carrying the right ids between tools. An off-by-one choice of years changes the answer, and the verifier must catch it. Time is short, so keep the design simple and reuse plugin 3's rules and data verbatim.

## Read first

1. `~/nanoagent/docs/instructions/skills/publish-plugin/SKILL.md`.
2. `~/COMP580_yi10_3` in full, and `~/gap-report-notes.md`.

Patterns that still apply: decimal strings parsed with Fraction, informative errors stating the valid value, ids instead of item lists where lists can be long, the reference tool taking the full task input, the verifier rederiving every call from workspace files, `rule.py` identical word for word in `src/plugin/` and `verifier/`.

If anything here conflicts with SKILL.md, SKILL.md wins. Tell me about the conflict.

## Hard rules

- **uv only.** Keep `requires-python`, dependencies and the `slimconfig` source unchanged except for the package-data setting.
- **Verifier**: pure standard library plus `contract`; no LLM, clock, randomness, environment, network, subprocess, `open`, `eval`, `exec`, `getattr`, private attributes or writes. `Path(...).read_text()` only. Deterministic across two runs.
- **Rules in code, judgment to the model. No fallbacks. Only allowed top-level files.**
- **Never run `git push` or `gh repo create`, never make anything public, and do not commit unless I say so.**
- No em-dashes in any text you write.

## Setup

```bash
cd ~
rsync -a --exclude .git --exclude .venv --exclude CLAUDE.md COMP580_yi10_3/ COMP580_yi10_4/
cd COMP580_yi10_4
git init -b main
```

This file becomes the repo's `CLAUDE.md`. Rename everywhere (`nanoagent.yaml` id `gap-backtest`, name "Gap Backtest", README title, `pyproject.toml` name `nanoagent-gap-backtest`), version 0.1.0, `status: in-development`, LICENSE stays "Yuri", 2026. Remove the MinHash tools, signature code, cost model, task, tests and verifier modules. Keep `rule.py`'s frequent, similar, nested and Jaccard rules.

## Data

Add `~/gapmap-corpus-gen/derive_backtest.py`. It writes this plugin's JSON into `src/plugin/data/`:

- `acl-full`: every concept's name, its integer embedding (as in plugin 3), and its sorted paper indices; and for every paper, its year. Same papers and order as plugin 3's `acl-full`.
- `edge-cases`: hand-built, see Tests.

## Exact rules

Reuse plugin 3's definitions, applied to **a year range**: for years `first_year` to `last_year` inclusive, a concept's paper set is its papers published in those years.

- **Gap in a range**: two distinct concepts, each in at least `min_papers` papers of the range, similar by the integer cosine rule at `threshold`, not nested, with Jaccard of their paper sets in the range at most `max_jaccard`.
- **Co-occurrence in a range**: the number of papers in the range that mention both concepts.
- **Emerged gap** (the task's answer): a gap in the range from the corpus's first year to `cutoff_year`, whose co-occurrence in the range from `cutoff_year + 1` to the corpus's last year is at least `min_growth`. If `cutoff_year` is the corpus's last year, the later range is empty and no gap emerged.

## Tools

| Tool | Input | Output | Notes |
|---|---|---|---|
| `describe_corpus` | `dataset` | first and last year, papers per year, concept count | |
| `find_gaps` | `dataset`, `first_year`, `last_year`, `min_papers`, `threshold`, `max_jaccard` | `gap_set_id`, the year range, related pair count, gap count, and the gaps with their intersection and union sizes in that range | Saves the gap set to `workspace/gaps/<gap_set_id>.json`. `gap_set_id` is deterministic from all inputs. Raises if a year is outside the corpus or `first_year > last_year`. |
| `count_cooccurrence` | `dataset`, `gap_set_id`, `first_year`, `last_year` | for every pair of the gap set, its co-occurrence count in the given range, plus the range | The model passes the id, never the pairs. The range may be any valid range, including one that overlaps the gap set's own range: the tool does not decide which range is right. An empty range (`first_year > last_year`) is allowed only as `cutoff_year + 1 > last year`; propose how to express that cleanly (for example, the tool accepts `first_year = last year + 1` and returns zero counts). |
| `exact_emerged_gaps` | full task input | concept names, the gaps at the cutoff with their sizes, the post-cutoff counts, and the emerged gaps | **Reference only.** Not in the task's `tools`. |

The tools must not combine the two stages or know `cutoff_year`; choosing the two ranges is the model's job.

## Task

- id `find-emerged-gaps`, runner `agent`, tools `[describe_corpus, find_gaps, count_cooccurrence]`, reference `exact_emerged_gaps`.
- Input: `dataset`, `cutoff_year`, `min_papers`, `threshold`, `max_jaccard`, `min_growth`.
- Output: `gaps_at_cutoff` (integer, how many gaps existed by the cutoff) and `emerged` (list of pairs, a < b).
- Instructions: define gaps, the two stages and emergence precisely, state in words that the cutoff year belongs to the "before" stage, and that an empty `emerged` list is correct when nothing emerged. Do not prescribe the exact sequence of tool calls beyond what the definitions require.

## Verifier

`verify_task`, in order, first failure decides:
1. Malformed: known concepts, a ≠ b, no duplicates in either order; `gaps_at_cutoff` ≥ 0.
2. Gap count: `gaps_at_cutoff` equals the reference.
3. Precision: every submitted pair is an emerged gap in the reference.
4. Provenance: every submitted pair was returned by a `count_cooccurrence` call with a count of at least `min_growth`, for a gap set whose saved file holds that pair.
5. Recall: all emerged gaps are submitted. The result is valid only when the submitted set equals the reference exactly. Score: 1.0 when valid; otherwise propose a partial score (for example F1 of the emerged sets, and 0 if the gap count is wrong) and explain it at Checkpoint 2.

`verify_output` rederives each call from the saved gap files.

## Tests

Mirror the earlier plugins, plus the year boundaries: the stage-1 range ending at `cutoff_year - 1` or `cutoff_year + 1` gives a wrong answer that fails; the stage-2 range starting at `cutoff_year` (overlapping) gives a wrong answer that fails; `cutoff_year` equal to the last year gives an empty `emerged` list; a pair whose post-cutoff count is exactly `min_growth` and one at `min_growth - 1`; a concept frequent overall but below `min_papers` before the cutoff; a gap whose Jaccard is exactly `max_jaccard` at the cutoff. `edge-cases` must contain each situation by construction, with a short year range (for example 2018 to 2021).

## Work plan and checkpoints

Stop at each checkpoint and wait for my OK.

1. Setup, rename, derive data. **Checkpoint 1**: for `cutoff_year` in {2019, 2020, 2021} and a few settings near plugin 3's (`threshold` 0.70; `min_papers` scaled to the shorter range; `max_jaccard` around 0.005 to 0.01): gaps at the cutoff, and emerged gaps for `min_growth` in {1, 3, 5, 10}. Show the emerged pairs for one setting as a sanity check. Also show how much the answer changes under each off-by-one mistake, so we can pick instances where those mistakes actually change the answer.
2. **Checkpoint 2**: proposed instances (two main ones on `acl-full` with different cutoffs, one with `cutoff_year` equal to the last year, and edge-cases), each with at most about 150 gaps at the cutoff and where every off-by-one mistake changes the answer; plus the partial score proposal.
3. `contract.py`. **Checkpoint 3**: show it.
4. Tools, manifest, verifier, tests.
5. UI, product page, README (`## Tools`, `## Layout`, `## Develop and run`, the instance table, the rules, the verifier order, the data source and license).
6. All checks: `uv lock`, `uv sync --extra dev`, `uv run pytest`, `uv run ruff check .`, `uv lock --check`, `nanoagent plugin inspect .`, SKILL.md section 8. Status `ready`. Run a scripted agent end to end through the real MCP server and sandboxed verifier, both with correct ranges and with each off-by-one mistake. **Checkpoint 4**: results, plus the exact instruction and tool text the model will see.

## Report notes

Keep them in `~/backtest-report-notes.md`, never in this repo: derivation command, chosen instances with reasons, the off-by-one table, every verifier case and verdict, test output, and limitations (for example: emergence is measured by co-occurrence counts only; later papers may combine the concepts for reasons unrelated to the gap; the corpus covers only 2016 to 2024, so long-term emergence is not observable; the same exact-phrase matching and embedding limitations as plugin 3).