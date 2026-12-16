# [ ] pogo-calculate-verifier

Author: Hosung Kim (hosung-k1m)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, mobile game stats

Difficulty: Medium
  - Reason: The agent has to fetch the game's data file, find the right species or regional form, know the level and minimum scores each way of catching allows (a raid is level 20 with every score at least 10, an egg takes the trainer's level when it was picked up), then try every combination with the CP and HP formulas; memory of base stats or the formulas easily misses a combination or keeps a wrong one

Skill summary: A Pokémon GO player who just caught a Pokémon asks how strong it really is underneath; each Pokémon has three hidden scores from 0 to 15 (attack, defense and HP, its "IVs") that decide whether it is worth keeping and powering up; from what the game shows (its CP and HP), how it was caught (wild, raid, egg) and the in-game appraisal, it lists every combination of hidden scores and level that fits, using the game's own base stats and formulas; for example, a 2,387 CP Mewtwo from a regular raid can only be a perfect 15/15/15 at level 20

Background (non-technical general description): Pokémon GO is a popular mobile game in which players catch creatures that each have hidden strength values, called IVs, and a power rating, the CP. Players use online IV checkers to narrow down those hidden values from what the game shows, such as CP and hit points. The task draws on a community-maintained copy of the game's data files

## [ ] Task prompt

- Example: Just caught a 2,387 CP Mewtwo from a regular raid. What are its IVs?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Any Pokémon GO player can use it, and it can work together with other game skills
- Unique and specific to the task prompt: No
  - Reason: It works for any fresh catch, not just these five Pokémon
- Reasonable: Yes
  - Reason: Players check IV spreads to decide which Pokémon to keep
- Why this specific skill: The pinned data commit, the encounter rules and the appraisal bands are given only in the skill
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the full list of spreads and levels the prompt asks for. The expected list is computed by iv.py over base stats and multipliers saved from the pinned Game Master (game_master.py), not pasted. The line form, one line per level and none are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; the sorted lines must equal the expected set exactly, so a missing spread, an extra one or a wrong level is rejected
- Corner cases: CP is computed with floats and int(), so a value that lands on an exact integer could differ from the game's own rounding. The stats table holds only the five species the cases use. Duplicate lines are rejected; extra spaces are not

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #73 (hosung-k1m, hk63): hk63 - add rsu-next-vest and cases 006-010 for dinner-plan-verifier, minesweeper-verifier, pogo-calculate-verifier, tetris-verifier
- Merged: yes (on the merged branch the 10-case check passes for all ten cases)
- What changed: cases 006-010 added (prompt-only): 006 a weather-boosted Mewtwo raid catch; 007 a Gible hatched from an egg received at trainer level 41 (now 42); 008 a wild Raichu, not the Alolan form, with a zero-star appraisal; 009 a wild Larvitar at trainer level 44, no weather boost; 010 a Dragonite from field research claimed to be a hundo (no spread fits: none). Skill, env and cases 001-005 unchanged.
- Review points it touches: Task prompt: five more prompts. Difficulty: the new cases turn on encounter rules (weather-boosted raid level, egg level from when the egg was received, Alolan versus normal form, an appraisal, a research catch whose claimed IVs are impossible).
- Your update:
