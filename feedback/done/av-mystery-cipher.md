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
