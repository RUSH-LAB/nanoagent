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
