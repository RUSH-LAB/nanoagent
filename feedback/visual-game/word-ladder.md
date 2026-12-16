# [ ] word-ladder

**Decision: Drop. A word puzzle played for fun (a bet, a classroom wall, a book club challenge) and the textbook breadth-first search exercise (the classic word ladder interview problem); what counts as a real word depends on the author's word list**

Author: Letian Li (TheMissingPower)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, word puzzles

Skill summary: It finds the shortest chain of real four-letter words that gets from one word to another by changing one letter at a time, or shows that no such chain exists

Background (non-technical general description): A word ladder is a classic word puzzle, invented by Lewis Carroll, in which one word is turned into another by changing a single letter at a time, with every step being a real word. Puzzle makers and players want the shortest such chain. The task uses a standard list of valid words for the game

## [ ] Task prompt

- Example: Settling a bet with my partner: what's the shortest word ladder from LOVE to HATE, changing one letter at a time?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on one fixed dictionary, the 3,903 four-letter ENABLE words that come with the skill, and no other word list is allowed
    - Why bundle: Anyone who plays or sets word ladders can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any pair of four-letter words
- Reasonable: No
  - Reason: A word puzzle played for fun and a textbook search exercise
- Why this specific skill: Whether a ladder exists and how short it is depends on the exact word list, which the skill supplies
- Could other common skills do it: No
  - Reason: The run has no internet access, and the word list exists only in the skill; another list would give different shortest ladders or no ladder

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the answer is a shortest ladder, or No ladder. The expected length comes from a breadth-first search in ladder.py over words.py, which its docstring says is the same list as the skill's dictionary. Any shortest ladder passes, as the skill says, and for cases 002 and 003 a pasted ladder is asserted to be shortest. The format is in the skill
- Too vague, what it would miss: Not too vague; it checks the two ends, every word in the dictionary, one letter changed per step, no repeats and the exact length
- Corner cases: It lowercases the answer before checking, so an uppercase ladder passes though the skill says lowercase. Case 004 (aqua to hurl) depends on the search result and is "No ladder" only if no path exists

Feedback from human on verifiers:

TBA
