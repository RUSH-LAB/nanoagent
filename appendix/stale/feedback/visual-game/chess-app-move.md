# [ ] chess-app-move

**Decision: Revise. The chess app and the move rule are invented: the "right" move is a greedy capture rule, not what a chess player would play. Rebuild it on a real chess board and a real engine (Stockfish), so the right move is the engine's best move**

Author: Zeyu Yang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, chess

Difficulty: TBA
  - Reason: TBA

Skill summary: It reads the chess position from a screenshot of a chess app, picks a move using fixed selection rules, and plays it by clicking on the screen

Background (non-technical general description): Chess apps show a board on screen that players click to move pieces, and the task imitates a person who is mid-game and wants the next move chosen and played for them. It requires reading the position from a screenshot, applying a stated move-choosing rule and clicking the right squares, as a computer-use agent would

## [ ] Task prompt

- Example: It's my move in the game I have open in my chess app. Could you look at the board, pick the move and play it for me?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on one chess app's window, its pixel layout and click rules, and on the skill's own way of choosing a move
    - Why bundle: Anyone who plays in this app can use it to play a move, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any position in the app, not just this prompt
- Reasonable: Yes
  - Reason: Someone may want a move picked and played in their app for them
- Why this specific skill: The agent has to read the screenshot, click the app's pixels and choose by the skill's own rules (mate, then gain after a recapture)
- Could other common skills do it: No
  - Reason: The app is only reachable through the skill's tool and the rules for choosing the move exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks that the answer names the move the prompt asks for and that the app's record shows exactly that move played by clicks. The expected move comes from a solver (move.py:best_move, python-chess on the session's position, following the skill's rules), not pasted, and the answer line and the click record are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the move exactly and replays the recorded clicks to check that the session was not edited and played exactly that move
- Corner cases: When the rules choose no move, best_move gives None and the expected line becomes Move: None (move.py:expected_answer) with moves [None], while the skill says Move: none and no move played, so that case would reject a right answer; none of the five cases was checked to be one, and whitespace in the answer is removed

Feedback from human on verifiers:

TBA
