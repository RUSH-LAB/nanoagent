# [ ] cipher-crack

**Decision: Duplicate of av-mystery-cipher, which is kept. Cracking a Caesar shift is one of the six ciphers av-mystery-cipher already covers, and any model can do it without the skill. Both authors get credit**

Author: Yifei Wang (a-little-hoof)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, cryptography

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a secret message where every letter was moved the same number of places along the alphabet, it tries all 26 possible moves, finds the one that gives readable English, and says what the message is and which letter was the key

Background (non-technical general description): The Caesar code is one of the oldest and simplest secret codes: every letter is replaced by the letter a fixed number of places later, so with a move of 3, "CAT" becomes "FDW". It shows up in geocaching hints, kids' secret notes, puzzle hunts and escape rooms. Since there are only 26 possible moves, anyone can crack it by trying them all and seeing which one reads as English

## [ ] Task prompt

- Example: The final hint on this geocache page is encrypted, and the cache description says it's a Caesar shift. Here it is: VYYU EXNOB DRO DRSBN LOXMR PBYW DRO LBSNQO. What does it say?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a shifted message can use it, and it can work together with other puzzle or text skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Caesar shift message, not just these prompts
- Reasonable: Yes
  - Reason: People do get stuck on shifted hints in puzzles and old notes
- Why this specific skill: The skill fixes what the key means (the letter it was enciphered with) and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the key and the message the prompt asks for. The message is computed from the ciphertext by a shift function in verifiers/cases.py, and only the key letter is typed by hand per case. Both lines, uppercase, and the exact two-line block are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the Key line and the Message line exactly, so a wrong key or one wrong letter is rejected
- Corner cases: Spaces inside a line are collapsed in reply.py, so a message with doubled spaces would be accepted; otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #78 (RixinLiu, yw251): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: no, for this task: staff removed it from tasks/, and the merge of #78 keeps that removal (the PR only added cases 006–010, which would re-create the folder with no skill); the rest of #78 is merged
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py), with 006–010's ciphertexts in attached notes, for a task staff already removed from tasks/
- Review points it touches: Decision (duplicate of av-mystery-cipher): not addressed; its files alone would re-create the folder with no SKILL.md, which fails `./run.sh check`
- Your update:
