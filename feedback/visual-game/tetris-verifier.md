# [ ] tetris-verifier

**Decision: Drop. Interesting but not a real need: no player asks an AI where to drop a piece in a game played for fun; it is a visual reasoning test of the model (read the board from a screenshot, then search every rotation, column and order of the coming pieces) rather than a skill, like shape-scene-qa, and the puzzle-mode scoring is the author's own**

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, block puzzle

Skill summary: It looks at a screenshot of a falling-block puzzle board, along with the piece in hand and the pieces coming next, and works out the best place to drop the current piece

Background (non-technical general description): Tetris is a well-known falling-block puzzle game in which pieces of seven shapes drop onto a grid and complete rows disappear. Players and game-playing programs must decide where to place each piece, looking at the board and the upcoming pieces. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Stuck on today's puzzle in my block game. I have a T piece to drop, and the last two pieces are an O and an I but the game won't say which comes first. Where should the T go so I end with the fewest blocks on the board? Screenshot attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill depends on this one puzzle's own rules: a 10 by 8 board, rotations counted clockwise, columns counted from 1, and a score of cells left in the worst piece order
    - Why bundle: Anyone who plays this kind of block puzzle can use it, and it can work together with a skill that reads screenshots
- Unique and specific to the task prompt: No
  - Reason: It works for any board screenshot and any pieces still to come
- Reasonable: No
  - Reason: No user would do this; it is a visual reasoning test for a model
- Why this specific skill: The best drop is defined by the worst order of the hidden pieces, which is only in the skill
- Could other common skills do it: No
  - Reason: General knowledge of the falling-block game does not give the 10 by 8 board, the worst-order scoring, or the rotation and column numbering, so they exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the drop the prompt asks for and accepts any drop that the exact worst-case search (search.grade) rates optimal (drops.py:44). But the board is typed into each verifier_00N.py by hand from the screenshot, so a misread screenshot would not be noticed. Rotation and Column lines are stated in the skill
- Too vague, what it would miss: Not too vague; it replays the exact adversarial search and rejects a drop that is not optimal or not a legal drop for the piece
- Corner cases: None found; equal drops such as the O's rotation 0 and 2 are all graded by score so both are accepted. Only the Rotation and Column lines are allowed, any extra line is rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #73 (hosung-k1m, hk63): hk63 - add rsu-next-vest and cases 006-010 for dinner-plan-verifier, minesweeper-verifier, pogo-calculate-verifier, tetris-verifier
- Merged: yes (on the merged branch the 10-case check passes for all ten cases)
- What changed: cases 006-010 added, each a screenshot.png of a board with the current piece and the pieces to come (006 a J with I, O, S to come; 007 a T with Z; 008 an L with I; 009 a J with O; 010 an O with I and T, where the best play clears the board). Skill, env, solver and cases 001-005 unchanged. Case 010's BOARD in its verifier was compared with its screenshot and matches; 006-009 were not compared.
- Review points it touches: Decision (Drop: no player asks an AI where to drop a piece in a game played for fun, a visual reasoning test, the author's own puzzle scoring): not addressed; the new cases are more screenshots of the same kind.
- Your update:
