# [ ] duplicate-bridge-scorer

**Decision: Drop. Bridge is not a common game for most people, and clubs score and rank every hand with their scoring software, so few people would ask for it**

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, bridge scoring

Skill summary: In a bridge club tournament every table plays the same hand of cards; given what each table bid and how many tricks it took, it works out each table's points under the official scoring rules, then ranks the tables against each other on that hand (one point for each table you beat, half a point for each tie)

Background (non-technical general description): Bridge is a card game for four players in two teams. In club tournaments ("duplicate bridge") every table is dealt exactly the same cards, so luck is taken out and teams are compared on how well they played the same hand. Each table's result is scored with the official points table of the game, which depends on the bid, the tricks taken and whether a team is "vulnerable" (a status fixed by the hand number), and then each table is ranked against the others who played the same hand

## [ ] Task prompt

- Example: Can you matchpoint board 9 from Tuesday's game? I've attached the results export from the club spreadsheet. I need each table's N-S score and the matchpoints for both sides.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the rules of duplicate bridge (Law 77, the 16-board vulnerability cycle) and the club's results export format
    - Why bundle: Any bridge club director can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any board of any duplicate game, not just this prompt
- Reasonable: No
  - Reason: Bridge is a niche game, and clubs score it with software
- Why this specific skill: The scoring table and matchpoint rule are specific to duplicate bridge
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks each table's N-S score and both matchpoints, as the prompt asks. The expected lines are computed from the case's export (or the told results) by the scorer in verifiers/bridge.py and scores.py, not pasted. The line format and the matchpoint rule it enforces are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every table's score and both matchpoints exactly (scores.py check_scores)
- Corner cases: None found; ties give half points, pass-outs score 0, and boards over 16 use the cycle again. A matchpoint written as 3.0 is accepted and a score written with a plus sign is rejected, both fine

Feedback from human on verifiers:

TBA
