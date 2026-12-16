# [ ] retrieval-metrics-auditor

**Decision: Mergeable into lsh-ast-canonicalizer, which is kept in [technical/lsh-ast-canonicalizer.md](../technical/lsh-ast-canonicalizer.md). Same project as the other LSH tasks (a code search over MBPP problems): this step scores the search system's test runs with standard measures (recall, precision, MRR, hit rate, response times); on its own it is textbook ML-engineer work, so it joins the group, valuable but too technical. The author gets credit**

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
