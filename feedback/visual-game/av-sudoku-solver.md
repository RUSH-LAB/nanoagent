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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | visual-game (box not ticked) | Still holds: PR #63 only added cases 006-010. SKILL.md, sudoku.py, grid.py and 001-005 are unchanged, and the task is still about reading a sudoku from a screenshot. |
| Task prompt | Natural ("I've been staring at this one for ages and I'm stuck. Can you finish it for me?") | Still natural: "The app keeps telling me I've made a mistake somewhere but it won't say where, and I've used all my hints for today..." (006). None of the prompts says how to read the grid. |
| Skills | solve-sudoku: givens are the plain-colour digits; skip entries and notes; "No solution" when none; nine-row answer block | Unchanged. |
| Verifier | Backtracking solver computes the answer from givens typed by hand from each screenshot; exact match of all nine rows or "No solution" | Unchanged and still computed by code (grid.py:13-16). I checked the typed GIVENS of 006-010 against their screenshots and they all match. Each case has exactly one solution, except 005 and 007, which have none (I counted with a separate solver). It checks no rule the skill doesn't state. |
| Use cases | 001-005 | 001-010, each a different grid. In 006 the player's wrong entry is r9c9 = 3 (should be 2), so counting entries as givens gives "No solution". 007 has no solution although nothing repeats. 008 has pencil notes in most cells (24 givens). 009 is almost finished, with 9 cells empty. 010 is in dark mode. Weak: in 009 and 010 every player entry is correct, so solving with the entries counted as givens gives the same grid. Neither case tests the "leave entries out" rule; they only test reading the screenshot. |
| Difficulty | Medium | Medium. Only 006 (a wrong entry) and 008 (notes) are harder to read. 009 is easier, because its answer is mostly already on screen. |

- Open points from the staff review: the givens are typed by hand and no code checks them against the image. This is still how it works, but the 006-010 givens match their screenshots. "No solution" must still match exactly (grid.py:32-34), which is the form the skill's Output format gives.
- New problems: 009 and 010 don't test the entries-vs-givens rule (see Use cases). grid.py:28 says "gen.py counts them", but there is no gen.py in verifiers/. The claim itself is true: each case has one solution or none. `./run.sh check task=av-sudoku-solver` gives only the expected error that 006-010 are present.
- **Suggested decision: visual-game** — the new cases are real screenshots, their givens are typed correctly, and the answers are computed by code, so nothing changes the reason the task is in visual-game. If staff want more coverage, 009 or 010 could include a wrong player entry, as 006 does.
