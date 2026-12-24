# [ ] lsh-ast-shingler

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept as the base of the merge (in [technical/lsh-ast-canonicalizer.md](../../appendix/stale/feedback/technical/lsh-ast-canonicalizer.md): valuable but too technical for the release). Another step of the same copied-code checker, by the same author: turning a Python file into counts of small overlapping pieces of its structure, a profile for comparing code; the five lsh tasks can be merged later into one copied-code checker. The author gets credit**

Author: Omar Dajani (omar-dajani)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: code analysis, near-duplicate detection

Difficulty: TBA
  - Reason: TBA

Skill summary: It turns a Python file into counts of small overlapping pieces of its structure, a profile that ignores names so similar code can be spotted

Background (non-technical general description): Near-duplicate detection, used for example to spot copied programming assignments, compares files by small overlapping pieces called shingles. Here the pieces come from a Python file's syntax tree, so the comparison ignores names and formatting. This is one step in a plagiarism detection pipeline

## [ ] Task prompt

- Example: I'm building a near-duplicate checker for intro CS homework. Can you compute the AST 3-shingles of the attached fizzbuzz submission and save them as shingles.csv?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill follows the dedup pipeline's own way of cutting a syntax tree into shingles, including which nodes it leaves out and the order it walks them in
    - Why bundle: Anyone building a near-duplicate code check can use it, and it works together with the other steps of an LSH pipeline
- Unique and specific to the task prompt: No
  - Reason: It works for any Python file and any k, not just this prompt
- Reasonable: Yes
  - Reason: Near-duplicate detection of homework or code clones is a real need
- Why this specific skill: The shingle list depends on the pipeline's own node rules, such as dropping Load, Store and Del and walking fields in ast order
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know which nodes to leave out, the walk order or the CSV layout, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the shingles.csv the prompt asks for. The expected rows are computed from the case's own .py file by the solver in shingles.py (ast.parse, preorder walk, Counter in first-occurrence order), not pasted. The header and row order it enforces are both in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every shingle row and count exactly, in order (shingles.py:46-54)
- Corner cases: Blank lines are ignored and rows are compared as parsed CSV, so a CRLF file passes. The expected node names come from the Python that runs the verifier, while the skill says 3.13, so a different version could change node names. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #52 (omar-dajani, od20): Add use cases 006-010 to the five lsh tasks
- Merged: yes
- What changed: added use cases 006-010 (AST shingles to shingles.csv: a package __init__ with only a version string at 5-shingles, two LRU cache take-home solutions, a typed units.py at 2-shingles, a match-statement command handler at 3-shingles, an async price fetcher at 4-shingles; files and verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged; each new verifier computes EXPECTED with the existing solver from the case's own files.
- Review points it touches:
  - Decision (mergeable into lsh-ast-canonicalizer, technical): not addressed; the task stays separate, with five more cases.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into lsh-ast-canonicalizer (technical), one step of the same author's copied-code checker | Still holds: PR #52 only added cases 006-010; the task is still a separate pipeline step next to the other four lsh tasks |
| Task prompt | Natural (fizzbuzz homework, 3-shingles) | Natural: "We gave an LRU cache as the take-home for our backend opening, and two candidates sent in solutions that look awfully alike..." (007); each prompt gives a reason and a k, none restates the rules |
| Skills | ast-shingles: Python 3.13 ast, preorder by field order, drop Load/Store/Del, first-occurrence order, `shingle,count` CSV | Unchanged (`git diff 5e473e8e4 HEAD` touches no skill file) |
| Verifier | Computed from the case's .py by shingles.py, exact rows in order; the expected node names depend on the verifier's Python while the skill says 3.13 | Unchanged shared solver; verifier_006-010 each call `expected(case, file, k)` on the case's own file. All five build under Python 3.13 (0, 103, 42, 52, 115 rows); 009's `match` file does not parse below 3.10 |
| Use cases | 001-005 | 001-010. 007 (class, OrderedDict, `del`), 008 (annotations, kw-only args, k=2), 009 (match/case patterns), 010 (async with, await, a starred generator argument, k=4) add node kinds 001-005 lack; realistic files, no template. Weak: 006 (`__version__ = "2.1.0"`, 4 nodes, k=5) expects only the header line, so it tests one sentence of the skill and nothing else |
| Difficulty | TBA | Still TBA; the rules are mechanical with `ast`, so the risk is a model writing its own walker (text order, keeping Load/Store) instead of `ast.iter_child_nodes` |

- Open points from the staff review: Decision (merge into lsh-ast-canonicalizer): still open, the task stays separate. Python version corner case: still open, `tasks/lsh-ast-shingler/env/pyproject.toml:5` requires `>=3.13` while the root `pyproject.toml:5` allows `>=3.12,<3.15`, so the verifier's node names follow whichever Python runs it, not necessarily 3.13 as `skill/ast-shingles/SKILL.md:12` states.
- New problems: 006 is near-degenerate: its whole expected file is `shingle,count` (`verifier_006.py` docstring: "no shingles at all"); a model that writes any rows fails, but it checks no part of the walk. `./run.sh check task=lsh-ast-shingler` fails only on the expected 001-005 rule for 10-case tasks.
- **Suggested decision: mergeable** — the PR added five good-quality cases but did not touch what the decision rests on (a separate step of the lsh copied-code checker, to merge into lsh-ast-canonicalizer); consider replacing 006 with a file of at least k nodes when the lsh tasks are merged.
