# [ ] deadlock-doctor

**Decision: Drop. Real databases detect and break deadlocks by themselves within about a second, so no one picks sessions to kill by hand, the lock-monitor file is invented, and finding the waiting loops is a textbook coding exercise any model can do without the skill**

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, database locking

Skill summary: Given a table of programs that are stuck waiting on each other inside a database (A waits for B, B waits for C, C waits for A, so none can move), it finds every such loop and picks which program to stop in each loop so the rest can continue, choosing the one that throws away the least work and never one the person says must not be stopped

Background (non-technical general description): A database lets many programs change data at once. To avoid two programs changing the same record together, a program "locks" a record while it works on it, and others must wait. A deadlock is when programs wait on each other in a loop, like two cars each waiting for the other to back out of a narrow street, so nothing moves. The fix is to stop one of them, which undoes its unsaved work and frees the others

## [ ] Task prompt

- Example: Our order pipeline froze about ten minutes ago. I exported the lock monitor, attached. We can kill sessions to get things moving, but nothing from payments-api, those are live customer payments. Which sessions should I kill so we lose the least work?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any database admin or on-call engineer can use it with a lock monitor export, and it can work with other incident skills
- Unique and specific to the task prompt: No
  - Reason: It works for any lock monitor snapshot and any protected applications
- Reasonable: No
  - Reason: Real databases break deadlocks by themselves, so no one chooses which sessions to kill by hand
- Why this specific skill: The kill rule (fewest rows per cycle, ties by plain string order, never a protected application) and the stuck status are defined in the skill
- Could other common skills do it: No
  - Reason: Cycle finding is standard, but the skill alone says to kill one session per cycle, to pick by rows then id, and to kill nothing when a cycle is all protected

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the status, kill list, rows lost and locks freed the prompt needs. The expected answer is computed from the case's lock_monitor.csv by doctor.resolve_deadlock, with the protected applications taken from the prompt, not pasted. All four lines and their order are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all four lines exactly, so a wrong victim, a partial fix when a cycle is all protected, or a wrong lock list is rejected
- Corner cases: None found in the cases; doctor.validate rejects a session with 0 rows modified, so such an input would raise instead of being judged. Kill and lock lists use plain string order, so 10 comes before 9, as the skill says

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #71 (chengostalgic, jc270; with TheMissingPower, ll151): Complete ten team tasks with deterministic verifiers and ten cases each
- Merged: no: merging it into this branch conflicts in content in tasks/complementary-or-contrastive/verifiers/phonology.py, verifier_002.py, verifier_003.py and verifier_005.py, the staff rebuild on real languages (47d2a858e, 7cf3bca14) against the student's revision of the old made-up-language version; resolving would mean choosing between staff and student content, so the merge was aborted. (Its modify/delete conflict on tasks/deadlock-doctor/verifiers/snapshot.py, a task the staff deleted, would have kept the deletion.) The PR also contains #68's commit, whose complementary-or-contrastive cases 006-010 fail on this branch. Checked on the PR branch itself, the 10-case check passes for database-crash-recovery, trace-router-packet and file-permission-check; chess-forced-mate's new cases 006-010, put on this branch next to the staff's Stockfish solver, pass the 10-case check with all ten cases.
- What changed: cases 006-010 added (each a lock_monitor.csv: a spooler waiting on its own printer lock, two transfers tying with session IDs of different lengths, interleaved workers waiting for one unheld lock, a protected self-wait, three simultaneous cycles) and verifiers/snapshot.py changed. The task was deleted from tasks/ by the staff (bccb901fe, submissions/invalid.json) after the PR's base.
- Review points it touches: Decision (Drop: real databases break deadlocks themselves, the lock-monitor file is invented, a textbook exercise): not addressed; the new cases are more lock-monitor files.
- Your update:
