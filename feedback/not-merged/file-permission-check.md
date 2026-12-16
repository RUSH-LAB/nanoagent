# [ ] file-permission-check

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

### PR #71 (chengostalgic, jc270; with TheMissingPower, ll151): Complete ten team tasks with deterministic verifiers and ten cases each
- Merged: no: merging it into this branch conflicts in content in tasks/complementary-or-contrastive/verifiers/phonology.py, verifier_002.py, verifier_003.py and verifier_005.py, the staff rebuild on real languages (47d2a858e, 7cf3bca14) against the student's revision of the old made-up-language version; resolving would mean choosing between staff and student content, so the merge was aborted. (Its modify/delete conflict on tasks/deadlock-doctor/verifiers/snapshot.py, a task the staff deleted, would have kept the deletion.) The PR also contains #68's commit, whose complementary-or-contrastive cases 006-010 fail on this branch. Checked on the PR branch itself, the 10-case check passes for database-crash-recovery, trace-router-packet and file-permission-check; chess-forced-mate's new cases 006-010, put on this branch next to the staff's Stockfish solver, pass the 10-case check with all ten cases.
- What changed: new task, per the PR in place of the author's dropped avl-tree-operations. Skill check-file-access (from saved ls -l and getfacl output and the passwd and group files, whether Linux users can read, write, list, create in or delete a path, and where access stops); env/; 10 cases (a session transcript, ls output with passwd and group, ACL dumps): two clerks in the owning group, a primary group listed with no members, a default ACL entry granting nothing on the folder itself, an owning-group member with no permissions not falling through to other, sticky T and setgid S folders and root, a mask; shared solver in verifiers/. It passes the 10-case check on the PR branch.
- Review points it touches: every field is empty (new task).
- Your update:
