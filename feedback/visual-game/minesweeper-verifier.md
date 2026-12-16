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
- Your update: Drop confirmed (2026-12-16): the new cases are more bot and engine logs and do not change why the task was dropped; it stays in visual-game.

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Drop: a test tool for Minesweeper bot builders, a general coding exercise, made-up boards | Still holds: the skill and 001-005 are unchanged, and 006-010 are again bot or engine developers' logs and tests |
| Task prompt | Natural (001, a bot's JSON log) | Natural: "My sweeper bot crashed right after it printed its plan, so I never found out how that game would have gone." (006). The new prompts are natural, but every one comes from someone who builds a Minesweeper bot or engine |
| Skills | Bundle; general replay rules for any 5x5 board; not reasonable | Unchanged (SKILL.md is not in the diff since 5e473e8e4): index `row × 5 + column`, flood through diagonals, pass over cells already open, the three answer lines |
| Verifier | Computed by game.play from the case's board and order; win hard-coded at 21 open cells (4 mines) | Still computed by code: verifier_006-010 parse each case's own file (console text, JSONL game 3, numpy grid, `ast` of the test, x/y log) and call `expected()`. Every new board has 4 mines, so the 21-cell win holds; `game.play` raises if a case has another count (game.py:57) |
| Use cases | 001-005 | 001-010: 006-010 differ in file format (console trace, JSONL, numpy dump, pytest file, engine log with x/y) but not in the job; the reasoning is the same replay each time. Weakest: 007, a loss on the first planned click (`Reveals: 4`), so once the right game is picked only the opening flood count (14) is real work |
| Difficulty | Not rated | Easy to medium: one flood fill and a short replay on a 25-cell board; the new traps are format ones (x/y transposed in 010, picking game 3 in 007, a 0/1 grid in 008) |

- Open points from the staff review:
  - Not an everyday need (a test tool for bot builders): still open; 006 (console.txt), 007 (overnight_games.jsonl), 008 (solver_dump.txt), 009 (test_replay.py), 010 (game.log) are all bot or engine developers' files.
  - General coding exercise any model can do without the skill: still open; the skill and replay rules are unchanged, and the new cases add only parsing.
  - Made-up boards and click lists: still open; the new boards are invented 5x5 games with 4 mines each (e.g. 006 console.txt:3, 010 game.log:3-6).
  - Win hard-coded at 21 open cells: still safe, every new case has 4 mines; game.py:57 fails clearly otherwise.
- New problems: none in the verifiers. Expected answers I computed: 006 won 21, 007 lost 14, 008 won 21, 009 lost 20, 010 won 21. 010's log line "opened 8 cells" (game.log:8) matches the flood the replay computes from x=2 y=0. `./run.sh check task=minesweeper-verifier` fails only on the 001-005 count line, as expected for a 10-case task.
- **Suggested decision: visual-game** — the PR adds five well-formed cases with code-computed answers, but it does not address why the review dropped the task: it is still a niche bot-testing tool and a general replay exercise on invented boards.
