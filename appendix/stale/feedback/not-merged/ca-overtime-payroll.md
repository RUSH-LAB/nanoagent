# [ ] ca-overtime-payroll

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
- Merged: no: its checks fail on the merged result. On a merge into this branch, complementary-or-contrastive cases 006-010 cannot compute EXPECTED (verifier_006.py: phonology.solve(*WORDS, "k", "q") raises "ValueError: too many values to unpack (expected 2)", the same in 007-010): they are written against the solver the staff rebuilt after the PR's base (47d2a858e, 7cf3bca14), and use the made-up-language word sets the staff Revise decision replaces. The PR is one commit and is not merged in part; on the same trial merge the 10-case check passes for ca-overtime-payroll, whs-handicap-index, shortest-path-grid and word-ladder. The same commit is also in #71.
- What changed: new task, per the PR in place of the author's dropped json-repairer. Skill: each hourly employee's regular, overtime and double-time hours and gross pay for a California pay period from a time clock punch report; env/; 10 cases, each employees.csv and punches.csv (a cafe with a salaried manager who punched in, a care home with a Wednesday workweek and no seventh-day pay across two workweeks, a gym with four ten-hour days, a hotel with overnight audits split at midnight, a bar shift past midnight, a landscaping crew with two workers of the same last name); solver verifiers/payroll.py. It passes the 10-case check on a trial merge.
- Review points it touches: every field is empty (new task).
- Your update:

### PR #71 (chengostalgic, jc270; with TheMissingPower, ll151): Complete ten team tasks with deterministic verifiers and ten cases each
- Merged: no: merging it into this branch conflicts in content in tasks/complementary-or-contrastive/verifiers/phonology.py, verifier_002.py, verifier_003.py and verifier_005.py, the staff rebuild on real languages (47d2a858e, 7cf3bca14) against the student's revision of the old made-up-language version; resolving would mean choosing between staff and student content, so the merge was aborted. (Its modify/delete conflict on tasks/deadlock-doctor/verifiers/snapshot.py, a task the staff deleted, would have kept the deletion.) The PR also contains #68's commit, whose complementary-or-contrastive cases 006-010 fail on this branch. Checked on the PR branch itself, the 10-case check passes for database-crash-recovery, trace-router-packet and file-permission-check; chess-forced-mate's new cases 006-010, put on this branch next to the staff's Stockfish solver, pass the 10-case check with all ten cases.
- What changed: the same new task as #68 (the same commit), with no further change in #71.
- Review points it touches: every field is empty (new task).
- Your update:
