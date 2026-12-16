# [ ] tic-tac-toe-best-move

**Decision: Drop. Textbook game search (minimax) any model writes without the skill, which only says to try every move and how to write the answer; like tetris-verifier, no one asks an AI for their move in a game played for fun, and one case is a developer checking a bot**

Author: andrewhamara
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, tic-tac-toe

Skill summary: It works out the best next move for the player to move in a tic-tac-toe game in progress, on a small or larger board, by searching through every way the game could go

Background (non-technical general description): Tic-tac-toe is the familiar two-player game of placing X and O marks on a grid to get a line of them, played here on the classic 3 by 3 board and a larger 4 by 4 board. Anyone playing or building a game player would want to know the strongest move from a given position

## [ ] Task prompt

- Example: Playing noughts and crosses with my niece and she's got me stuck. I'm X and it's my turn. The top row is O, O, X from left to right. The middle row is X, then an empty centre, then O. The bottom row is empty, X, empty. Where should I go?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone can ask for the best move in a tic-tac-toe game, and it can work together with other game skills
- Unique and specific to the task prompt: No
  - Reason: It works for any 3 by 3 or 4 by 4 position
- Reasonable: No
  - Reason: Textbook minimax on a game played for fun, not a real need
- Why this specific skill: It makes the agent search the whole game with code and fixes how a win, draw or loss is ranked and how cells are named
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the one best move the prompt asks for. The expected move is computed by a full game search (ttt.py:value) from the board, which is typed into each verifier_00N.py from the prompt; the code asserts exactly one best move per board. The Move line and cell names are stated in the skill
- Too vague, what it would miss: Not too vague; it compares the cell exactly, and a move that only draws where another wins is rejected
- Corner cases: None found; the check is case-insensitive (ttt.py:84) so MOVE: B2 would be accepted, which is harmless. Boards with several equal best moves are not in the cases

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #64 (andrewhamara, ah315 and itamarbaryossef, ib38): Tasks (ah315, ib38): use cases 006-010 for nine kept tasks, and cinema-seat-map, a new task
- Merged: no: the PR is one commit across ten tasks and cannot be merged in part, and most of it does not make sense on this branch. It adds cases to caption-writer, which the staff dropped and deleted from tasks/ after the PR's base (c6c2e1943, listed in submissions/invalid.json), so merging would re-create a partial task folder; it adds cases to six tasks the staff review dropped (photo-editor, receipt-top-item, svg-chart-qa in unreasonable/; puzzle-solver, shape-scene-qa, tic-tac-toe-best-move in visual-game/ with Decision: Drop) without addressing the drop reasons; and the new tsp-map cases keep stops as metres on a grid, which the tsp-map Revise decision rules out. Its checks themselves pass (10-case check on pr-64: cinema-seat-map, mnist-math and tsp-map pass every check on all 10 cases).
- What changed: cases 006-010 added: 006 win at once rather than block, 007 only the centre holds the draw, 008 a fork for X on 4 by 4, 009 O loses whatever it plays and the best move loses latest, 010 a fork for O on 4 by 4. Skill and solver (ttt.py) unchanged.
- Review points it touches: Decision: the drop (textbook minimax any model writes; no one asks an AI for their move in a game played for fun) is not addressed: the new cases are more positions.
- Your update:
