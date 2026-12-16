# [ ] pc-recheck-planner

**Decision: Drop. Developer-only work for ML engineers, and DVC already answers it itself (dvc status lists what changed, dvc repro --dry prints which stages would rerun); beyond that it is a simple dependency walk any model can do without the skill**

Author: Zihe Liu (ZiheLiu0424)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, data pipelines

Skill summary: It works out which stages of a data pipeline have to be rerun after some parameters changed and which can safely reuse their cached results

Background (non-technical general description): DVC (Data Version Control) is an open-source tool for machine-learning projects that describes a workflow as a chain of stages, such as preparing data and then training a model, and saves their results so that unchanged stages need not run again. When someone changes a setting, they need to know which stages must be rerun and which can reuse saved results. The people who need this are data scientists and ML engineers

## [ ] Task prompt

- Example: Trying trigrams on the review classifier, so I set featurize.ngrams from 2 to 3 in params.yaml. Before I kick off dvc repro on the shared box, which stages are going to run again and which will it just take from the cache? dvc.yaml and dvc.lock are attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a DVC pipeline can use it, and it can work together with other pipeline skills
- Unique and specific to the task prompt: No
  - Reason: It works for any DVC pipeline and any set of changed params
- Reasonable: No
  - Reason: It is developer-only work, and DVC already answers it with dvc status and dvc repro --dry
- Why this specific skill: It states how stages link through deps and outs, treats a stage missing from dvc.lock as one that must run, and never sends work upstream
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the rerun and reuse lists the prompt asks for. The expected sets are computed by a solver (planner.py, rerun.py) from the case's dvc.yaml and dvc.lock, not pasted. It accepts any rerun order that puts each stage after its dependencies, as the skill says, and the Reuse list sorted by name
- Too vague, what it would miss: Not too vague; the rerun set must equal the expected set exactly and the reuse list must match, so a missed downstream stage or a reused stage that is not cached is rejected
- Corner cases: The solver reads params only as dotted names or as a dict keyed by params file (rerun.py params_of), and links stages only by exact dep and out strings, so a directory out used by a file dep would not link. Sorting is Python's codepoint order, which differs from a case-insensitive "sorted by name" if stage names mix capitals.

Feedback from human on verifiers:

TBA
