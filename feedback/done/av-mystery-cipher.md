# [ ] av-mystery-cipher

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, cryptography

Difficulty: Hard
  - Reason: The agent must work out from the coded text alone which of six overlapping ciphers was used, then find the key with letter counts and trial scripts, and finally pick the most specific name; several messages are short or keyed, so it takes many tries and a wrong name or one wrong letter fails it

Skill summary: Given a secret message where the letters have been swapped for other letters, it works out how they were swapped and turns the message back into readable English

Background (non-technical general description): A secret code (cipher) hides a message by swapping its letters. For example, moving every letter 3 places along the alphabet turns "cat" into "fdw". Some codes always swap a letter the same way, and others change the swap as they go. Newspapers print these as puzzles called cryptoquotes. Without being told which code was used, you can still crack it from clues: in English, "e" is the most common letter, and short words such as "the" and "and" show up often. The kinds of code are listed in the skill

## [ ] Task prompt

- Example: Today's cryptoquote in the paper has me beat. Can you crack it?

  L IBPO OX ODB IXXUT EBMKYTB L ILTDBU OX ALHB UBALEBZKOBAF, OX CZXPO XPAF ODB BTTBPOLKA CKMOT XC ALCB, KPU TBB LC L MXYAU PXO ABKZP IDKO LO DKU OX OBKMD. - DBPZF UKHLU ODXZBKY
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who solves puzzles, cryptoquotes or geocaches can use it, and it can work together with other puzzle skills
- Unique and specific to the task prompt: No
  - Reason: It works for any message in one of the six ciphers, not just this prompt
- Reasonable: Yes
  - Reason: People get stuck on cryptoquotes, geocaches and puzzle hunt clues and want the text and the cipher
- Why this specific skill: It fixes the six cipher names and which one to name when several fit, for example caesar before affine
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the cipher name and the decoded text the prompts ask for. The expected answer is computed in crack.py from the ciphertext and the key pinned in each verifier (the key is not in the prompt) and checked to encode back to the ciphertext. The two-line answer and the most specific name rule are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the method name and every word of the message exactly, case and punctuation included
- Corner cases: The method is named from the key, so a text whose ciphertext fits a more specific cipher than the one used (for example a short vigenere that is also caesar) would be marked wrong for the right decoding; the skill's most specific rule covers this. Lines are stripped and blank lines dropped, so a decoded message split over two lines is rejected. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #63 (aidenvierra, ahv5): av- tasks: add use cases 006 to 010 to each of the five tasks
- Merged: yes
- What changed: cases 006-010 added, each verifier holding only the key as a fact and computing the plaintext with the shared solver (crack.py, cipher.py): 006 Caesar shift 11 on a postcard (postcard.txt); 007 Vigenère with keyword orchard on an escape room card, text in the prompt; 008 affine a = 5, b = 12 on a forum post (forum_post.txt); 009 a progressive shift from 0, punctuation and digits skipped, text in the prompt; 010 a random letter substitution on a letter (letter.txt). SKILL.md, env/, cases 001-005 and the solver unchanged.
- Review points it touches: Task prompt: five more prompts (three with the message in an attached text file, two pasted). Difficulty: the review's reason (find which of six ciphers from the text alone, then the key) now covers five more ciphers and keys, including a keyed Vigenère and a random substitution.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (Hard; parsing, cryptography) | Still holds: PR #63 only added cases 006-010 and their verifiers. The skill, solver (crack.py, cipher.py) and cases 001-005 are unchanged |
| Task prompt | Natural: a cryptoquote, geocache, puzzle hunt, notebook and text message | Still natural, e.g. 006 "Found this old postcard in a box of my nan's stuff, it's from her brother in the 1950s by the look of the stamp…". 008 ("People are saying it's a simple substitution") and 010 ("some kind of letter swap code") point toward `substitution`, which tests the most-specific rule (008 is affine) |
| Skills | Six ciphers and a most-specific naming rule; bundle | Unchanged (SKILL.md:27 most-specific rule, two-line `<answer>` format) |
| Verifier | Code works out the plaintext from the pinned key and checks it encodes back; name from the key | Same for 006-010: each pins only the key (shift 11, keyword orchard, 5x+12, progressive 0/+1, a 26-letter mapping), and `solve` works out the method and text. All five load and give sensible English. Pasted cases go through `told` (crack.py:46). It checks no rule that the skill leaves out |
| Use cases | 001-005 | 001-010. The new cases mirror the old ciphers one for one (010↔001 substitution, 007↔002 vigenere, 008↔003 affine, 009↔004 progressive), plus 006 caesar, which the old set lacked. Keys, lengths and texts differ in substance (keyword length 7 vs 5; step 1 from 0 vs step 2 from 3; a 1950s postcard and a forum post vs a cryptoquote and a geocache). Plaintexts are invented, not real quotes like 001 |
| Difficulty | Hard | Still Hard overall. 006 (caesar) is easy, as 005 (atbash) was. 007 (keyword of 7 over ~140 letters) and 009 (short, ~100 letters) are the hardest new ones |

- Open points from the staff review: (1) Method named from the key, so a ciphertext that also fits a more specific cipher would fail. Still as designed (crack.py:17 `method`, SKILL.md:27), and no case 006-010 is ambiguous: each key's `method` matches the cipher the case names. (2) A decoded message split over two lines is rejected (crack.py:55). Still open, but the skill requires one line, so this is intended. Human verifier feedback is still TBA.
- New problems: none that block. Small point: three of the five new framings are an elderly relative's old papers (006 postcard, 010 letter, alongside 004's notebook), and three come as an attached text file (006, 008, 010). The ciphers and texts still differ, so this is not a template.
- **Suggested decision: done** — The new cases add a caesar case, a keyed Vigenère, an affine case that the prompt's "simple substitution" hint pushes away from its correct name, and a long substitution. Each case's answer is computed from its own key and checked by round-trip encoding.
