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
