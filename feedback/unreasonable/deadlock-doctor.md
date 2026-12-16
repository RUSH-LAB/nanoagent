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
