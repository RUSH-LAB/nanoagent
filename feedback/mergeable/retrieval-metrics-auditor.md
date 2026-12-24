# [ ] retrieval-metrics-auditor

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept in [technical/lsh-ast-canonicalizer.md](../../appendix/stale/feedback/technical/lsh-ast-canonicalizer.md). Same project as the other LSH tasks (a code search over MBPP problems): this step scores the search system's test runs with standard measures (recall, precision, MRR, hit rate, response times); on its own it is textbook ML-engineer work, so it joins the group, valuable but too technical. The author gets credit**

Author: Aneesha Nayak (aneesha2500)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, retrieval evaluation

Difficulty: TBA
  - Reason: TBA

Skill summary: From the results of a test of a search system, it computes how many of the right documents were found, how many found documents were right, and how fast the searches were

Background (non-technical general description): A retrieval system, such as a code or document search, returns a ranked list of results for each query, and engineers evaluate it against known correct answers. Standard measures include recall, precision, mean reciprocal rank (how high the first correct result appears), hit rate and response time. Machine-learning engineers who run these evaluations need to audit the output of a run

## [ ] Task prompt

- Example: Can you audit last night's retrieval run? It's the LSH retriever on AST features at threshold 0.3, top 5, over our 15 MBPP probe queries. The harness's per-query output is attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the eval harness's own per-query output (results.jsonl or results.csv) and its metric rules
    - Why bundle: Any team running retrieval evals can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any run's output file, not just these five
- Reasonable: Yes
  - Reason: People need the same metrics for every run so they can compare retrievers
- Why this specific skill: Precision is always over 5, queries with nothing relevant are left out, and percentiles use the nearest rank
- Could other common skills do it: No
  - Reason: Those metric choices are only in the skill, and a general agent would likely differ on precision, empty queries and percentiles

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the nine metrics the prompt asks for. The expected lines are computed from the case's results file by a solver (metrics.py) with exact fractions, and the format and rounding are in the skill
- Too vague, what it would miss: Not too vague; counts and latencies must match and rates must be within 1e-9, so a wrong fourth decimal is rejected
- Corner cases: The numbers are parsed as floats, and nan passes because abs(nan - x) > 1e-9 is false (metrics.py check_answer), so Recall@5: nan would be accepted. Fewer decimals than 4 on an exact value, like 0.5, is also accepted

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #48 (aneesha2500, an127): Tasks of an127: cases 006-010 for four tasks, a rounding fix, and new task harness-run-comparison
- Merged: yes
- What changed: added use cases 006-010 (five new MBPP eval runs: AST MinHash-LSH at two band settings, token 3-gram full scan, TF-IDF over problem statements with and without a cutoff; results.jsonl/results.csv files; verifier_006.py-010.py using the existing metrics.py). Skill, cases 001-005 and metrics.py unchanged.
- Review points it touches:
  - Decision (mergeable into lsh-ast-canonicalizer, technical): not addressed; the task stays separate.
  - Verifier, Corner cases: unchanged (nan and fewer decimals still accepted); the new cases add empty retrievals, fewer than 5 results and queries with nothing relevant.
  - Difficulty (TBA): PR's Codex pilot 10/10 right, 4.6 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into lsh-ast-canonicalizer (technical): textbook ML-engineer metrics step of the LSH code-search project | Still holds: PR #48 added only cases 006-010; skill and metrics.py unchanged, and the new cases are again MBPP retriever runs (LSH, token 3-gram, TF-IDF) |
| Task prompt | Natural ("Can you audit last night's retrieval run?...") | Natural: "I tightened the AST LSH again, 16 bands of 8 rows with a 0.4 threshold... I have a feeling most of them came back with nothing" (006); 010 is a terse "numbers please". No rules restated in the prompts |
| Skills | Nine metrics; precision always over 5, empty-relevant queries left out, nearest-rank percentiles, half-up 4 decimals | Unchanged (no diff in skill/ since 5e473e8e4) |
| Verifier | Computed by metrics.py from the case's results file with exact fractions; nan and fewer decimals accepted | Unchanged; verifier_006-010 call the same `answer()` on each case's own file. Every rule it checks is stated in the skill |
| Use cases | 001-005 | 001-010, same nine-line answer each time; 006-010 differ in data shape, not in job: 006 85% empty retrievals, 007 CSV with 12/18 queries unjudged, 008 cutoff gives short lists (precision-over-5 trap), 009 only 5/16 evaluated with recall 1.0 (teammate's "too good" doubt is wrong), 010 only 2/12 evaluated. Data consistent with each prompt (007 and 010 always return 5, 008 returns 0-5). No weak case |
| Difficulty | TBA | PR's Codex pilot 10/10. Each case's answer changes under recall-over-all-queries and interpolated p95 (checked by script); 006/008/009 also under precision-over-retrieved. Mechanical once the skill is read: easy |

- Open points from the staff review:
  - Mergeable into lsh-ast-canonicalizer: still open, the task stays separate (no change outside use-cases/ and verifiers/verifier_006-010.py).
  - nan accepted (`abs(nan - x) > 1e-9` is false): still open, `tasks/retrieval-metrics-auditor/verifiers/metrics.py` `check_answer` unchanged.
  - Fewer than 4 decimals on an exact rate (0.5) accepted: still open, same line; the skill asks for all 4.
- New problems: none. `./run.sh check task=retrieval-metrics-auditor` reports only the expected "use-cases/ must hold exactly 001.json ... 005.json".
- **Suggested decision: mergeable** — Only cases were added; the task is still the metrics step of the LSH code-search group and the staff reason for merging it is unchanged. The two verifier leniencies (nan, short decimals) remain to fix when merged.
