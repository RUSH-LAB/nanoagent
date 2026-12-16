# [ ] minesweeper-verifier

**Decision: Drop. Replaying a planned list of Minesweeper clicks is a test tool for people who build Minesweeper bots, not an everyday need, and opening cells and spreading through the zeros is a general coding exercise any model can do without the skill; the boards and click lists are made up**

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, minesweeper

Skill summary: It replays a planned click order on a known Minesweeper board and reports which clicks actually opened something, whether the game was won or lost, and how many safe cells ended up open

Background (non-technical general description): Minesweeper is the classic puzzle game in which a player clicks cells on a grid to reveal them while avoiding hidden mines, and numbers show how many mines are adjacent. People who build bots that play the game need a checker that replays the bot's planned clicks to see what really happened, whether the game was won or lost

## [ ] Task prompt

- Example: My minesweeper bot logged its run in bot_run_017.json, the board, its first click and the order it planned to click everything else. Can you replay it and tell me how the run actually went?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone testing a Minesweeper bot can use it, and it works together with other game and log skills
- Unique and specific to the task prompt: No
  - Reason: It works for any 5x5 board and click order
- Reasonable: No
  - Reason: It is a test tool for Minesweeper bot builders, not a realistic everyday task
- Why this specific skill: What counts as a reveal (clicks a flood already opened are passed over) and where the game ends come from the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the replay the prompt asks for. The expected lines are computed from the case's board and click order by game.play in game.py and replay.py, and the three lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the reveal list, the result and the open count exactly
- Corner cases: A win is hard-coded at 21 open cells (game.py:25), which is right only for 4 mines, as every case has. Spaces around commas are tolerated. A click order that does not list every covered cell raises an error rather than being judged

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #73 (hosung-k1m, hk63): hk63 - add rsu-next-vest and cases 006-010 for dinner-plan-verifier, minesweeper-verifier, pogo-calculate-verifier, tetris-verifier
- Merged: yes (on the merged branch the 10-case check passes for all ten cases)
- What changed: cases 006-010 added, each with the board and clicks in a developer's file: 006 a crashed bot's console output, a win reached only by flooding through diagonal zeros; 007 the third of five games in an overnight JSON-lines log; 008 a solver's numpy dump with mines as a 0/1 grid; 009 an unfinished regression test (test_replay.py), a loss; 010 a game engine's log with cells as x (column) and y (row). Skill, env and cases 001-005 unchanged.
- Review points it touches: Decision (Drop: a test tool for people who build Minesweeper bots, a general coding exercise, made-up boards): not addressed; the new cases are again bot developers' logs and tests.
- Your update:
