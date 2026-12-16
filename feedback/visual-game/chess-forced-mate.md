# [ ] chess-forced-mate

**Decision: Revise. The ground truth comes from a hand-written brute-force search in the verifier, which can be very slow; use a real chess engine (Stockfish, a pinned version) as the ground truth instead, for example by asking it for the mate distance of every legal first move so every mating first move is still listed**

Author: JC Cheng (chengostalgic)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, chess

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a chess position described in words, it works out the fewest moves in which the player to move can guarantee checkmate, whatever the opponent does, and lists every first move that achieves it

Background (non-technical general description): Chess puzzles in magazines and apps often say "White to move, mate in 2": there is a way to force checkmate in two moves, however the opponent replies. Solvers want to know how fast the win is and which first move starts it, and there can be more than one. Players also ask this about positions from their own games, such as "could I have forced mate there?". The answer is exact, since every possible reply has to be checked

## [ ] Task prompt

- Example: Puzzle from a magazine, White to move. White has the king on e1, rooks on a1 and h1, the queen on e6, a knight on h5 and pawns on b6, d7 and f2. Black has the king on d3, a bishop on h3 and pawns on a6, b4, c3, c7, g7 and g3. How quickly can White force mate, and with which first moves?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill sets its own rules for the position: no castling and no en passant unless the person says so, and a search limit of 4
    - Why bundle: Anyone with a chess puzzle can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any position and any mate depth up to 4
- Reasonable: Yes
  - Reason: People solve chess puzzles and want every mating first move
- Why this specific skill: The rules for castling, en passant, stalemate, the search limit and listing every first move are fixed by the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the fewest mate depth and every first move the prompts ask for. The expected answer is computed by an exhaustive search (mate.py:solve) on the FEN for each prompt, with castling and en passant only where the prompt says so, and the answer lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the depth and the whole sorted list of first moves exactly, so a missing first move, an extra one or a longer mate is rejected
- Corner cases: None found; stalemate and insufficient material are not counted as wins as the skill says, and whitespace is ignored so Mate in:2 is accepted

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #71 (chengostalgic, jc270; with TheMissingPower, ll151): Complete ten team tasks with deterministic verifiers and ten cases each
- Merged: no: merging it into this branch conflicts in content in tasks/complementary-or-contrastive/verifiers/phonology.py, verifier_002.py, verifier_003.py and verifier_005.py, the staff rebuild on real languages (47d2a858e, 7cf3bca14) against the student's revision of the old made-up-language version; resolving would mean choosing between staff and student content, so the merge was aborted. (Its modify/delete conflict on tasks/deadlock-doctor/verifiers/snapshot.py, a task the staff deleted, would have kept the deletion.) The PR also contains #68's commit, whose complementary-or-contrastive cases 006-010 fail on this branch. Checked on the PR branch itself, the 10-case check passes for database-crash-recovery, trace-router-packet and file-permission-check; chess-forced-mate's new cases 006-010, put on this branch next to the staff's Stockfish solver, pass the 10-case check with all ten cases.
- What changed: cases 006-010 added on the task as it was before the staff's Stockfish rebuild (8333b493f): 006 White still has queenside castling rights, mate in 1; 007 White's pawn ending, 2; 008 Black in check after e2-e4 with en passant on e3, 3; 009 White's lone rook against a bare king, 2 (none found); 010 Black's bishop pair, searched to 4 since the prompt names no limit. Each verifier calls mate.solve(fen, n), the interface the staff kept. No change to skill, env or solver.
- Review points it touches: Decision (Revise: use a pinned Stockfish as the ground truth): already done by the staff; these cases do not touch it, and with the staff's solver they compute EXPECTED (the 10-case check passes, 006-010 in under 2 s each). Task prompt: five more prompts covering castling, en passant, a pawn ending and a lone rook.
- Your update:
