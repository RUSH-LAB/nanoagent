# [ ] av-sudoku-solver

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, sudoku, puzzles

Difficulty: Medium
  - Reason: The solving is one short program, but the agent has to read the digits from a screenshot, keeping only the printed givens and ignoring the player's own entries and notes; one misread digit gives a different puzzle, and some puzzles have no solution

Skill summary: Given a screenshot or photo of a sudoku, it reads the digits the puzzle started with, ignoring anything the player filled in, and fills in the rest of the grid, or says the puzzle can't be solved

Background (non-technical general description): Sudoku is a number puzzle on a 9 by 9 grid. Some digits are printed at the start, and you fill in the empty cells so that every row, every column and every 3 by 3 box holds 1 to 9 exactly once. In a sudoku app, the player's own guesses and small pencil notes appear on the same grid as the printed digits, usually in a different colour, and the guesses may be wrong. Some puzzles have no solution at all, for example when a digit was copied wrong

## [ ] Task prompt

- Example: I've been staring at this one for ages and I'm stuck. Can you finish it for me?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who plays sudoku in an app can use it, and it can work together with other puzzle or image reading skills
- Unique and specific to the task prompt: No
  - Reason: It works for any 9x9 sudoku screenshot, not just this prompt
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It says which digits in a screenshot are the puzzle's givens: the player's own entries and notes are left out
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the solved grid, or No solution, that the prompts ask for. The expected answer is computed by a backtracking solver in sudoku.py from the givens, which are typed by hand in each verifier from the screenshot. The nine-line answer and No solution are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all nine rows exactly
- Corner cases: If a given was mistyped from the screenshot the expected grid would be wrong, and nothing in the code checks the typed givens against the image. "No solution" must match exactly in case and wording. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #63 (aidenvierra, ahv5): av- tasks: add use cases 006 to 010 to each of the five tasks
- Merged: yes
- What changed: cases 006-010 added, each a screenshot.png and a verifier holding the givens read from it as facts and solving with the shared solver (grid.py): 006 the player's entries in blue, one wrong; 007 givens with no solution though no row, column or box repeats (checked: the givens in verifier_007.py match the screenshot); 008 an expert puzzle with the player's pencil notes in many cells; 009 a nearly finished puzzle, most cells the player's; 010 a dark mode screenshot, givens in white and entries in teal. SKILL.md, env/, cases 001-005 and the solver unchanged.
- Review points it touches: Task prompt: five more prompts. Difficulty: the review's reason (keep only the printed givens, ignore the player's entries and notes; some puzzles have no solution) is now exercised by entries (006, 009), notes (008), dark mode (010) and an unsolvable puzzle (007). Decision: the task stays in visual-game/; the PR does not bear on that decision.
- Your update:
