# [ ] puzzle-solver

**Decision: Drop. The block-puzzle game and its level files are made up, and checking which piece fills the gap is a few lines of code (compare the gap's cells with each piece's cells, shifted to the corner) that the skill spells out and any model can do without it; it is game-developer work, not an everyday need**

Author: Itamar Bar-Yossef (itamarbaryossef)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, block puzzle

Skill summary: It looks at a level of a block-puzzle game and finds which of the offered pieces fill the board's gap exactly

Background (non-technical general description): This is a made-up block-puzzle game in which each level has a board with one gap and a tray of pieces, and a piece that fills the gap exactly solves the level. Game designers and testers need to check that a level has a valid solution before releasing it

## [ ] Task prompt

- Example: Which of the pieces offered in level 7 fills the gap on the board exactly? The level file is attached. I'm checking the level is solvable before I ship it.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It depends on the game's own level file format and its rule that a piece is never rotated or mirrored
    - Why bundle: N/A
- Unique and specific to the task prompt: No
  - Reason: It works for any level file of this game, not just the level in the prompt
- Reasonable: No
  - Reason: The game is made up, and the check is a few lines of code
- Why this specific skill: The level file format and the no rotating or mirroring rule belong to this game
- Could other common skills do it: No
  - Reason: The file format and the rule that pieces only slide are only in the skill, so a general agent could wrongly allow rotation

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It asks which pieces fill the gap, and the expected names are computed from the level file by a solver (shapes.py with checks.fits) that compares the shifted cell sets. The answer format (names one per line in any order, or none) is stated in the skill
- Too vague, what it would miss: Not too vague; the set of names must match exactly, so a piece that only fits turned or mirrored, or a different shape with the same cell count, is rejected
- Corner cases: None found; names and none are compared without case, and the order is free. A name listed twice would be rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: cases 006-010 added, each a level file (level_36, 42, 09, 47, 53 .txt) and a verifier. Skill and solver unchanged.
- Review points it touches: Decision: the drop (a made-up block-puzzle game, a few lines of code the skill spells out, game-developer work) is not addressed: the new cases are more levels of the same game.
- Your update:
