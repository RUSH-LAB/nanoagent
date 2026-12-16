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
- Merged: yes (caption-writer's files left out; on the merged branch the 10-case check passes for all nine tasks)
- What changed: cases 006-010 added: 006 win at once rather than block, 007 only the centre holds the draw, 008 a fork for X on 4 by 4, 009 O loses whatever it plays and the best move loses latest, 010 a fork for O on 4 by 4. Skill and solver (ttt.py) unchanged.
- Review points it touches: Decision: the drop (textbook minimax any model writes; no one asks an AI for their move in a game played for fun) is not addressed: the new cases are more positions.
- Your update: Drop confirmed (2026-12-16): the new cases are more positions and do not change why the task was dropped; it stays in visual-game.

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Drop: textbook minimax any model writes; no one asks an AI for their move in a game played for fun; one case is a developer checking a bot | Still holds: PR #64 only added five positions; skill, solver and setting unchanged |
| Task prompt | Natural (001, playing with a niece) | Still natural chat: 006 "Me and my nephew are playing noughts and crosses on a napkin while we wait for food. I'm crosses and it's my go..."; but the premise (asking an AI mid-game for fun) is the same one the review rejected |
| Skills | Bundle; says only to search every move, how results rank and how cells and the answer are written; not reasonable | Unchanged (`git diff 5e473e8e4 HEAD` touches only use-cases/006-010 and verifier_006-010) |
| Verifier | Reasonable: best move computed by full game search (ttt.py:value) from the board typed into each verifier; exactly one best move asserted | Same: each verifier_006-010.py types the board and ttt.py computes the one best move; boards match their prompts (checked); every rule used (win sooner, loss later, cell names) is stated in the skill |
| Use cases | 001-005: 3 by 3 and 4 by 4 positions | 006 win now (c3), 007 only the centre draws (b2), 008 X fork on 4 by 4 (d2), 009 O loses anyway, latest loss (b4), 010 O fork on 4 by 4 (b3). Different positions, same kind of question; 006, 007 and 009 fall to the rules of thumb the skill calls insufficient |
| Difficulty | Not stated | Low: 006 is an immediate win, 007 the textbook centre reply, 009's best move is the forced block of X's b column (b3, b2, b1); only 008 and 010 need search |

- Open points from the staff review: drop reason (textbook minimax, game played for fun, not a real need): still open; the skill is unchanged and the new cases are more positions. Case 003 (developer checking a bot): still there (use-cases/003.json). Boards with several equal best moves: still none; ttt.py `answer` asserts one best move.
- New problems: 006, 007 and 009 are weak: the obvious move (win now, take the centre, block the three in column b) is the expected answer (verifier_006.py, verifier_007.py, verifier_009.py; values from ttt.py: 006 c3=5 vs block c1=3, 007 b2=0 vs others -3, 009 b4=-4 vs others -6).
- **Suggested decision: visual-game** — the PR adds positions but does not touch why the task was dropped: textbook game search with no real need behind it.
