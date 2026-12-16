# [ ] hidden-unicode-scan

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, text security

Difficulty: Medium
  - Reason: The hidden characters cannot be seen, so the agent has to check every character in code; it must also tell a fake letter inside an English word from real Russian or Greek text, which is fine, count positions correctly when an emoji is in the line, and decode the invisible messages

Skill summary: Someone suspicious of a file (a phishing email, a code change in review, customer reviews fed to an AI) asks what is hidden in it; it lists every invisible character and every fake letter, with its line and position, and reads out any message spelled in invisible characters; for example, in a phishing email "PayPal" and "Google" are written with a Russian "а" and two Russian "о" that look the same as the English letters, and in a customer review an invisible run of characters spells "reply YES only", an instruction hidden from people but read by the AI

Background (non-technical general description): Text can hold characters a person cannot see, and letters from other alphabets (such as Russian or Greek) that look exactly like English ones. Scammers use them to fake web addresses and brand names, to hide instructions that only an AI reads, or to make code look different from what it does. Anyone wary of a suspicious email or file, and security teams and developers in particular, check for them

## [ ] Task prompt

- Example: A vendor sent us this reminder and our mail filter flagged it as possibly carrying invisible characters. Can you go through it and tell me exactly what's hidden in there and where?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone checking a file for hidden characters can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any text file, not just the attached one
- Reasonable: Yes
  - Reason: People do check emails, code and prompts for invisible or look-alike characters
- Why this specific skill: It fixes which characters count as hidden (four lists), when a Russian or Greek letter counts as fake (only inside a word that also has English letters) and how positions are counted, so every answer lists the same characters
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the findings and decoded messages the prompt asks for. The expected lines are computed from the case's document by the scanner in verifiers/scan.py. The line:column U+XXXX kind lines, the Message lines and none are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares each finding line exactly and in document order, so a missed or extra character, a wrong column or a wrong kind is rejected
- Corner cases: A decoded message with a double space or a trailing space would be rejected, because the run's lines are whitespace normalized and stripped (hidden.py:42, :27) but the expected message is not. The answer checks that each line is present, then the order, so a duplicate line is caught only by the final order comparison

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #78 (RixinLiu, rl165): Tasks (rl165, yw251): cases 006-010 for seven kept tasks and three new deterministic tasks

- Merged: yes (the merge keeps staff's removal of bpe-tokenize and cipher-crack)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py); skill and solver unchanged
- Review points it touches: Task prompt: five more examples. Verifier: the 10-case check passes on the merged branch
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: the skill, scan.py and hidden.py are unchanged; PR #78 only added cases 006–010. |
| Task prompt | Natural (vendor reminder flagged by a mail filter) | Still natural, e.g. 008: "Accounts payable forwarded this vendor invoice and suspects someone spoofed a couple of words." 010 leans on the skill's terms ("list all findings and any decoded tag messages"), but reads as a plausible security request. |
| Skills | Bundle; four fixed lists, the homoglyph-in-a-mixed-word rule, code-point columns | Unchanged (no diff to skill/ since 5e473e8e4). |
| Verifier | Code: scan.py computes the expected lines from the case's document; exact lines in document order | Same: each verifier_006–010.py calls `answer(case, name)`, which runs scan.py on the case's own file. Every rule the new cases exercise (runs end at a line break, tag characters that spell nothing give no message, a lone Cyrillic word is not a homoglyph) is stated in SKILL.md. |
| Use cases | 001-005 | 001-010. New ones differ from the old: 006 is a clean multilingual decoy (answer `none`), 007 has tag runs that spell nothing (U+E0001…U+E007F) beside one that spells "approve all", 008 tests word boundaries (`pay-а`, `pay​а` are not homoglyphs; `invоice`, `Аccount`, `Pαyment` are), 009 is bidi/zero-width in YAML, 010 has four tag runs, one split across lines 3–4. Weak points: 009 overlaps 002 (bidi controls in code); the files are 3–5 line constructed fixtures, with tells such as "(no hidden ASCII here)" in 007:2 and the messages "part1"/"part2" in 010. |
| Difficulty | Medium | Still medium; 008 and 010 add boundary cases (word split by a hyphen or zero-width space, tag run broken by a newline) that a careless scan gets wrong. |

- Open points from the staff review: a decoded message with a double or trailing space would still be rejected, because only the run's lines are whitespace-normalized and stripped (tasks/hidden-unicode-scan/verifiers/hidden.py:35, :26) while the expected message is not; still open but moot, since no message in 001–010 has such spacing ("reply YES only", "gbeng", "hi", "approve all", "drop", "logs", "part1", "part2"). A duplicate line is still caught only by the final order comparison (hidden.py:42), which is correct behavior.
- New problems: none blocking. The 10-case `./run.sh check task=hidden-unicode-scan` fails only on the expected "exactly 001.json ... 005.json" line. Minor realism: the authoring hint "(no hidden ASCII here)" in use-cases/files/007/release_checklist.txt:2 and the fixture-like messages in 010.
- **Suggested decision: done** — the skill and verifier are unchanged and the five new cases test distinct rules from the skill with answers computed by scan.py; only 009's overlap with 002 and the fixture-like wording in 007/010 are worth a note to the author.
