# [ ] ce52-dungeon-replay-checker

**Decision: Drop. The game is invented, so only its makers would ask, and following moves on a grid is a short coding exercise any model can do without the skill**

Author: Charlie Esparza (ce52-rice)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, game replay

Skill summary: Given a small maze map and a list of a player's moves (up, down, left, right), it follows the moves one by one and says where the player ends up, how many keys and coins they hold, whether they reached the exit, and which moves were blocked

Background (non-technical general description): Think of a simple maze game drawn on graph paper: walls, coins to collect, keys that open locked doors, and an exit. The game saves each play as a list of moves. When a player or tester says the game behaved wrongly, for example gave the wrong number of coins, someone follows the moves on the map by hand to see what should have happened. The game is a made-up one, and its rules are summarized in the skill

## [ ] Task prompt

- Example: Got a bug report from a tester: on level 2 they say the game let them out with the wrong number of coins. I've put the level file and their recorded replay in the folder. Can you replay it by hand and tell me what the end state should be?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one game's own level file, replay log and rules, such as a key being spent on a door and every move after the exit being refused
    - Why bundle: Anyone who tests or moderates runs of the game can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any level and replay of this game, not just this prompt
- Reasonable: No
  - Reason: Only the makers of this one invented game would ask, and the replay is a short script
- Why this specific skill: The refusal rules (walls, edges, locked doors, moves after escape) are the game's own and exist only in the skill
- Could other common skills do it: No
  - Reason: The game is not a known one and its rules are only in the skill, so no other skill can know them

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the end state and refused moves the prompts ask for (use case 002 asks about coins, which the Coins line shows). The expected answer is computed from the case's level and replay files by a solver (dungeon.py:expected), not pasted, and the five lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all five lines exactly, so a wrong position, a missed refused move or a wrong key count is rejected
- Corner cases: None found; Rejected is accepted with or without spaces after commas, and a wait after escaping is refused as the skill says (dungeon.py:34)

Feedback from human on verifiers:

TBA
