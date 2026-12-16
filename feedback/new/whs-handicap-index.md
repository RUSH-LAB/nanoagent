# [ ] whs-handicap-index

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:


## Updates from student PRs

### PR #68 (TheMissingPower, ll151): Add ca-overtime-payroll and whs-handicap-index
- Merged: no: the PR is one commit across five tasks and cannot be merged in part. Its complementary-or-contrastive cases 006-010 are built from the submission's made-up-language word sets, which the staff Revise decision replaces with real languages, and against the solver the staff rebuilt after the PR's base (47d2a858e, 7cf3bca14): on a trial merge all five fail to compute EXPECTED (verifier_006.py: phonology.solve(*WORDS, "k", "q") raises "ValueError: too many values to unpack (expected 2)", the same in 007-010). It also changes shortest-path-grid (unreasonable/, Drop) and word-ladder (visual-game/, Drop) without addressing their drop reasons. On the same trial merge the 10-case check passes for ca-overtime-payroll, whs-handicap-index, shortest-path-grid and word-ladder.
- What changed: new task, per the PR in place of the author's mate-in-n (a duplicate of chess-forced-mate). Skill: a golfer's Handicap Index from their hole-by-hole round log and course ratings by the World Handicap System; env/; 10 cases, each rounds.csv and courses.csv (two years of rounds with only the latest 20 counting and blow-up holes capped, weather-shortened rounds of 13 and 14 holes, tee changes, two exceptional scores whose reductions add up, only three rounds, nine-hole rounds mixed in); solver verifiers/handicap.py. It passes the 10-case check on a trial merge.
- Review points it touches: every field is empty (new task).
- Your update:
