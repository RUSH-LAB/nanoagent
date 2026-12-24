# [ ] word-guess

**Decision: Drop. Refereeing a Wordle-style game is developer testing (four of five cases test the person's own game code) and a game played for fun, like tetris-verifier and tic-tac-toe; the game itself marks the tiles, and the rules are well known**

Author: Sara Wan (23saraw)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: game solving, word games

Skill summary: It referees one game of a five-letter word-guessing game, marking each guess, rejecting ones not allowed, and saying whether the word was solved and in how many attempts

Background (non-technical general description): Five-letter word-guessing games, made famous by Wordle, ask a player to find a hidden word in a limited number of tries, with each guess marked to show which letters are right. A referee program for such a game decides whether guesses are allowed and how each is marked. The task uses a version of those familiar rules

## [ ] Task prompt

- Example: I'm writing tests for the word game I'm building and need the expected tiles for one game. The hidden word is plant, and the guesses were typed in this order: alarm, xqzvy, plan, slant, giant, blank, plane, PLANT, plant. My allowed word list is attached. What should each guess show, was the game won, and in how many attempts?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The game's own rules: six scored attempts, invalid guesses cost nothing, later guesses are unplayed, and the marks are named HIT, NEAR and MISS
    - Why bundle: Anyone building or testing a five-letter word game can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any hidden word, guess list and word list
- Reasonable: No
  - Reason: Developer testing of a game played for fun; the game itself does it
- Why this specific skill: The handling of invalid and unplayed guesses and the repeated-letter marks follow this game's own rules
- Could other common skills do it: No
  - Reason: The run has no source for this game's rules, such as invalid guesses not using an attempt or the unplayed status, so another skill would have to guess them

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each guess's marks, whether the game was solved and the attempts. The expected lines are computed by code (rules.py, written apart from the student's code) from the guesses in the prompt and the attached words.txt. Every line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every guess line, Solved and Attempts are compared exactly
- Corner cases: None found; the cases cover capitals (Llama, TRACE), a guess not in the list (shpee), a four-letter guess (plan), repeated letters (creep, geese) and guesses after the game is over (including the invalid qq)

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #56 (23saraw, NetID not given in the PR; Sara Wan): Add use cases 006-010 to bill-split, meal-plan-grocery, schema-call-check, tool-index and word-guess
- Merged: yes
- What changed: added use cases 006-010 (guesses taken from an app event log, a support ticket, an in-app bug report, a debug replay and a multi-player CSV export; the hidden word looked up in a puzzle schedule (puzzles.csv) where needed, one answer not in the allowed-word list; verifier_006.py-010.py). Skill, cases 001-005 and referee.py unchanged.
- Review points it touches:
  - Decision (drop: refereeing a Wordle-style game is developer testing and a game): not addressed; the new cases recast it as support and QA work on logs.
  - Difficulty: PR's Codex pilot 7/10 right, 5.5 mean tool calls (005, 008, 009 wrong: attempts miscounted).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Drop: refereeing a Wordle-style game is developer testing of a game played for fun; the game itself marks the tiles. | Still holds: the new cases reframe it as support and QA ("what should the game have shown"), but the work is the same game referee the app's own code does. |
| Task prompt | Natural; 001 states the hidden word and guesses inline ("I'm writing tests for the word game I'm building..."). | Natural: 006 opens "A player swears the app scored their game wrong on November 2nd. I pulled the analytics events from their session..."; the guesses and answer now come from attached logs, not the prompt. |
| Skills | score-game: six scored attempts, invalid guesses cost nothing, later guesses unplayed, two-pass HIT/NEAR/MISS. | Unchanged (PR #56 touched no skill file). |
| Verifier | Code (rules.py, apart from the student's code) from the prompt's guesses and words.txt; every line exact. | Same check_game/rules.py; 006-010 read answer and guesses from the case's own files (events log, ticket regex, bug-report JSON, replay regex, CSV filtered by player and puzzle, sorted by time). No rule beyond the skill: trailing space and accents in 008 are invalid by "exactly five ASCII letters". |
| Use cases | 001-005 | 001-010. 006-010 differ from 001-005 in where the game comes from (event log with noise events, support ticket, French-keyboard bug report, debug replay, multi-player export with a `jun_park` decoy); the rules exercised are the ones 001-005 already cover (case, invalid, unplayed, repeated letters, six attempts), plus 007's answer missing from the word list. Same words.txt in all ten (identical md5). No weak case. |
| Difficulty | Not stated. | PR's Codex pilot 7/10 right (005, 008, 009 wrong: attempts miscounted). |

- Open points from the staff review: the Drop decision (developer testing, a game, the game itself does it): still open; the new prompts ask what the game "should have shown" (tasks/word-guess/use-cases/007.json:2, 009.json:2), which is the game's own job.
- New problems: rules.py still describes itself against the student's code and README ("written again apart from src/plugin/rules.py", "under the README's rules", tasks/word-guess/verifiers/rules.py:1,41), files not in this task; a comment only, the check is unaffected.
- **Suggested decision: visual-game** — the PR adds realistic log-based cases but does not change what the task is, a referee for a word game; keep it in visual-game (drop).
