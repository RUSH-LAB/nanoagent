# [ ] word-search-coordinate-solver

**Decision: Drop. Word search generators already print the answer key with the puzzle, and finding each word in all 8 directions from every cell is a textbook grid-search exercise any model does without the skill; a puzzle like crossword-grid-numbering**

Author: Raghav Bollam (raghavbollam)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, word puzzles

Skill summary: It makes the answer key for a word search puzzle by finding where each listed word starts and ends in the grid and which way it runs, or noting that it is not there

Background (non-technical general description): A word search is a familiar puzzle where words from a list are hidden in a grid of letters, running in straight lines in any direction. Teachers and puzzle makers produce an answer key that says where each hidden word is. The task asks for that key from a printed puzzle

## [ ] Task prompt

- Example: I made this word search for my second graders and need an answer key. For each word in the bank, where does it start and end, and which way does it run? I have a feeling the generator dropped one of the words, so tell me if any are missing.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows a fixed printout layout (title, spaced capital letters, WORD BANK) and its own key conventions: counting from 1, map directions and a set rule for choosing between repeated spots
    - Why bundle: Any teacher or puzzle maker can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any word search printout, not just this prompt
- Reasonable: No
  - Reason: Generators already print the key; a textbook grid search
- Why this specific skill: When a word fits in several places or reads both ways, the key must pick one spot, and only the skill's rule says which
- Could other common skills do it: No
  - Reason: Another skill could find the words but not know which spot, which direction name or which numbering to give when there are several

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every bank word's start, end and direction. The expected key is computed by a solver (rules.py) from the attached puzzle with the skill's cell and direction order. The line format is in the skill. It does not enforce the order of the lines or the exact wording, which the skill does state
- Too vague, what it would miss: Somewhat lenient on format: it compares the set of (word, four numbers, direction) and ignores line order, so a key in the wrong order or written as "1 2 3 4 E" passes. The positions themselves are compared exactly
- Corner cases: A trailing period or lower-case direction is accepted, while a line with extra text after the direction is rejected. The palindrome puzzle (003) depends on the earlier-end rule, which the solver follows

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #98 (raghavbollam, rrb6): Raghav Reddy Bollam (rrb6) - task submissions
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/006-010/ (a puzzle .txt each) and verifiers/verifier_006-010.py added, each using the task's shared solver; skill, solver and cases 001-005 unchanged. 006 DRUM found in three places, one answer per word; 007 a word whose first letters appear but not the whole word; 008 words from another puzzle's list (missing words); 009 words that read as other words backwards, two on the same squares (the start end matters); 010 one-letter element symbols in the bank
- Review points it touches: Decision: the task stays in visual-game/ as dropped; the PR adds cases and does not change the job, so the drop reason (generators print the key; a textbook grid search) is not addressed. Task prompt: five more prompts; 010's 'The one-letter symbols in the bank are intentional' exists to steer past the edge case
- Your update:
