# [ ] bloom-memory-auditor

**Decision: Drop. This is a coding task for engineers who built the bot, not something a person needs in daily life**

Author: Chia-Chun Chang (cccjoshua)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: debugging, bot memory

Skill summary: A bot uses a quick "have I done this already?" memory to avoid repeating actions; the skill checks that memory against the bot's full diary of what it did, and finds which actions the memory gets wrong and whether the memory is broken

Background (non-technical general description): A bot that explores something, such as a website or a game, tries many actions and should not repeat them. Keeping a full list of everything it did is slow to search, so it also keeps a small, fast memory (a "Bloom filter") that answers "have I done this already?". To stay small, this memory is allowed to make one kind of mistake: sometimes it says "yes, done" for an action never tried, and the bot wrongly skips it. It should never make the opposite mistake, saying "not done" for an action that was tried; if it does, the memory is broken. Checking it means comparing its answers with the bot's full diary

## [ ] Task prompt

- Example: Our exploration bot keeps skipping actions it never actually did, and I'm starting to think the Bloom filter we use as its already-tried memory is broken. I've attached our filter code, the snapshot it saved, the run's action log and the actions it has lined up next. Which of those next actions does the filter get wrong, and is it actually corrupted?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the team's own filter code, snapshot format and action log, where a SKIP line is not an attempt
    - Why bundle: Anyone who runs a bot with a Bloom filter can use it, and it can work together with other debugging skills
- Unique and specific to the task prompt: No
  - Reason: It works for any snapshot, log and list of actions in this format
- Reasonable: No
  - Reason: Only the engineers who built the bot would ever need it; it is a coding task, not a daily one
- Why this specific skill: What counts as tried and when a filter is corrupted are set by the skill
- Could other common skills do it: No
  - Reason: Other skills would not know that a SKIP line does not make a key tried, so they would count false positives wrongly

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the false positives, false negatives and corrupted flag. The expected answer is computed in audit.py and memory.py from filter.bin, actions.log and the candidate keys. Every rule and the three-line format are in the skill
- Too vague, what it would miss: Not too vague; it compares the sorted key lists exactly
- Corner cases: memory.py has its own copy of the hash code instead of loading each case's bloom.py; the five bloom.py files are identical, so it is fine now but a changed bloom.py would not be noticed. Duplicate frontier keys are merged. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #75 (howardlinn, cc365): Tasks (cc365, cl330): fixes and use cases 006–010 for our ten tasks

- Merged: no, for this task: staff removed it from tasks/ as a drop, and the merge of #75 keeps that removal (the PR's changes here are left out: a modify/delete conflict on bloom-memory-auditor's verifiers/audit.py, and new files only for the other two); the rest of #75 is merged
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); the solver verifiers/audit.py now compiles each case's own bloom.py from its text, and verifiers/memory.py is deleted; for a task staff already removed from tasks/
- Review points it touches: Decision (drop: a coding task for the bot's engineers): not addressed. The merge conflicts on verifiers/audit.py, which staff deleted with the task
- Your update:

### PR #76 (howardlinn, cc365): Harness pi-already-tried, gpt-oss-120b model, and report (cc365, cl330)

- Merged: no, for this task: as in #75, staff's removal is kept; the rest of #76 is merged
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); the solver verifiers/audit.py now compiles each case's own bloom.py from its text, and verifiers/memory.py is deleted; for a task staff already removed from tasks/
- Review points it touches: Decision (drop: a coding task for the bot's engineers): not addressed. The merge conflicts on verifiers/audit.py, which staff deleted with the task
- Your update:
