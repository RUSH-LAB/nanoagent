# [ ] group-stage-standings

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, football tournaments

Difficulty: Hard
  - Reason: Most cases have three or four teams level on points, and the agent must apply the right rule set step by step: matches only among the tied teams, applied again to those still level under UEFA but never under FIFA, then cards and the seeds, while leaving out postponed matches and those after the matchday asked about

Skill summary: Someone running a small football tournament (a charity five-a-side, an under-14 group, a pub league) sends the group's results sheet and says whether they use the FIFA (World Cup) or UEFA (European Championship) rules for ties; it works out the group table, at the end or after a given matchday, and the hard part is ranking teams level on points, where the two rule sets differ; for example, in one group Old Mill, Riverside and Canal Street all have 6 points: under UEFA's rules Old Mill comes first because it beat Riverside, while under FIFA's rules Canal Street would come first on overall goal difference

Background (non-technical general description): In football tournaments such as the World Cup and European Championship, teams first play in small groups, and the table ranks them by points. When teams are level, governing bodies such as FIFA and UEFA apply different ordered tiebreaker rules. Fans, journalists and statisticians need to work out the table correctly, including partway through the group

## [ ] Task prompt

- Example: I'm running the stats for our charity five-a-side tournament and we use the UEFA tiebreak rules for the group stage. Group A is Riverside Rovers, Hillcrest United, Old Mill Athletic and Canal Street FC, seeded in that order in the draw, and every result is in the attached results sheet. What's the final group table?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone running a league or tournament can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any group table under FIFA or UEFA tiebreakers
- Reasonable: Yes
  - Reason: Organizers of small tournaments need a correct group table and the tiebreakers are easy to get wrong by eye
- Why this specific skill: It sets out the FIFA and UEFA tiebreaker orders step by step (summarized in the skill, with the better seed in place of drawing lots), which are easy to mix up from memory
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the table the prompt asks for. The expected table is computed from the case's results.csv by the solver in verifiers/standings.py, with the teams in seed order and the matchday pasted from each prompt. The position. team: points lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line in rank order, so a swapped pair of tied teams or wrong points is rejected
- Corner cases: Case 001 (UEFA): Old Mill Athletic, Riverside Rovers and Canal Street FC all have 6 points and each won one of their three matches against each other; Canal Street scored fewest in those (1), and Old Mill beat Riverside 2-1 when the rule is applied again to the two still level, so Old Mill, Riverside, Canal Street, Hillcrest; FIFA's rules would put Canal Street first (overall goal difference +2). Whitespace around the colon is normalized (table.py) but team names are compared case sensitively. None found in the tiebreak logic

Feedback from human on verifiers:

TBA
