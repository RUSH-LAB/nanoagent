# [ ] arena-elo-board

Author: Rixin Liu (RixinLiu)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, model evaluation

Difficulty: Easy
  - Reason: The job is one short script that sorts the votes by time, drops duplicate, same-model and invalid rows, and applies the rating formula given in the skill; the only traps are the skip rules and keeping ratings unrounded

Skill summary: It turns a list of head-to-head model votes into a leaderboard that rates each model and shows how many times it won, lost and tied

Background (non-technical general description): Elo is a rating system originally invented for chess that raises or lowers a player's score after each head-to-head result. AI model arenas, where people vote on which of two anonymous chatbot answers is better, use it to rank models on a public leaderboard. Anyone running or reporting on such a comparison needs to turn the raw votes into ratings

## [ ] Task prompt

- Example: Can you turn this week's arena votes into a leaderboard? The export is attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It depends on the arena's own export columns, its vote values and its rules for which votes count (first vote of a battle, no self-play, tie (bothbad))
    - Why bundle: Anyone who runs an arena can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any arena export, whatever week or board settings
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The leaderboard order and format come from this arena's own conventions
- Could other common skills do it: No
  - Reason: The arena's conventions are specific

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the leaderboard and the skipped ids the prompt asks for. The expected lines are computed from the case's CSV by a replay in verifiers/elo.py (arena.py:30-46), with the start rating and K taken from the prompt in cases 002 and 004. Every format rule is in the skill's Output format. arena.py:39-44 refuses a case whose ratings sit near a rounding boundary
- Too vague, what it would miss: Not too vague; it compares every line exactly: place, model, rating to 2 decimals, W-L-T counts and the skipped ids in order
- Corner cases: The solver sorts by the timestamp text only (arena.py:33), so rows with the same timestamp stay in file order, which the skill does not say. Lines are compared after stripping only, so a rating with another number of decimals is rejected, as the skill requires

Feedback from human on verifiers:

TBA
