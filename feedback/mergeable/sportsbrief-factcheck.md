# [ ] sportsbrief-factcheck

**Decision: Mergeable into sportsbrief-budget, which is kept. Same job (a sports desk getting its news out): before a recap or brief runs, check each claim against the game's box score, reading the writer's wording ("topped 20", "20-plus", "held under 90") and noting claims the box score cannot settle; real 2025 NBA box scores, which the agent should look up itself rather than have attached, as real users do not attach them. The author gets credit**

Author: Haotian Xia (haotianxia)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, basketball stats

Difficulty: TBA
  - Reason: TBA

Skill summary: It fact-checks one-sentence claims about a basketball game against its box score, labelling each as supported, contradicted or not found, along with the figure the box score gives

Background (non-technical general description): A box score is the standard tabular summary of a basketball game, giving each player's minutes, points, rebounds and assists. Sports writers and fact-checkers verify statements in a draft story against it, marking each as supported, contradicted or not found

## [ ] Task prompt

- Example: I'm editing a recap of the Raptors' 110-97 home win over the Celtics on January 15, 2025. The box score is attached. Can you check each of these claims from the draft against it?

  1. RJ Barrett scored 22 points.
  2. RJ Barrett topped 22 points.
  3. Scottie Barnes dished out 9 assists.
  4. Jakob Poeltl pulled down fewer than 10 rebounds.
  5. The Boston Celtics were held under 100 points.
  6. Jayson Tatum logged over 30 minutes.
  7. Dejounte Murray added 10 or more points.
  8. Chris Boucher grabbed 10 rebounds.
  9. The Toronto Raptors put up 110 points.
  10. Ochai Agbaji had no more than 1 assist.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the newsroom's own labels, such as not found for a team's rebounds and no adding up of players for a team
    - Why bundle: Anyone who checks a sports recap against a box score can use it, and it can work together with other publishing skills
- Unique and specific to the task prompt: No
  - Reason: It works for any claims about any game with a box score in this format
- Reasonable: Yes
  - Reason: Fact-checking a recap against the box score is a real editing job
- Why this specific skill: The comparison words, what counts as not found and the output format are only in the skill
- Could other common skills do it: No
  - Reason: Other skills would not know that a team's only number is its score and that the label needs the looked-up number in parentheses

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the label and number for each claim the prompt lists. The expected lines are computed in verifiers/factcheck.py by rules.evaluate from the box score file and the claims pasted in each verifier file as structured values. The format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every line must match exactly, including the number in parentheses, so a wrong label or a wrong number fails
- Corner cases: None found; equal values (a stat of exactly N for "more than N") and players or teams not in the game are handled. The line match is exact, so extra spaces inside a line fail, though the skill's format has none

Feedback from human on verifiers:

TBA
