# [ ] zl166-league-tiebreak-auditor

**Decision: Mergeable into group-stage-standings, which is kept. Same job (build a standings table from match results and rank it with tie-breaks), here amateur leagues (five-a-side, kids', futsal) with their own points for a win, draw or loss and teams that have not played yet. The author gets credit**

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, sports standings

Difficulty: TBA
  - Reason: TBA

Skill summary: Someone running an amateur league (a five-a-side, a kids' league, a futsal league) gives the match results and their league's own points (say 2 for a win, 1 for a draw), and it builds the league table: games played, points, goals for and against, ranked by points and, when points are level, by goal difference and the other tie-breakers in order; for example, in a kids' league with 2 points a win, Hornets top the table with 5 points, and Comets and Bluebirds both have 2 points but Comets finish fourth on goal difference (-1 against -2)

Background (non-technical general description): Sports leagues, such as football (soccer) leagues, rank teams in a table by points earned from match results, and different leagues award different points and use different tie-breaking orders. League organizers and fans work out the table from the results. The rules are summarized in the skill

## [ ] Task prompt

- Example: Can you do the table for our Thursday five-a-side? There are six of us in the league: Athletico Lager, Borussia Teeth, Clean Sheets, Dynamo Kev, Inter Ya Nan and Real Sociable. So far Dynamo Kev beat Clean Sheets 2-1, Inter Ya Nan and Clean Sheets drew 1-1, Athletico Lager and Inter Ya Nan drew 1-1, Borussia Teeth beat Clean Sheets 4-1, Dynamo Kev and Inter Ya Nan drew 1-1, Dynamo Kev beat Real Sociable 1-0, Real Sociable beat Athletico Lager 2-1, Inter Ya Nan beat Borussia Teeth 1-0, Real Sociable and Inter Ya Nan drew 2-2, and Athletico Lager beat Borussia Teeth 2-1. Normal 3 for a win, 1 for a draw.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It uses the league's own points for a win, draw and loss and a fixed order of tie-breakers (points, difference, goals for, then name, with no head-to-head)
    - Why bundle: Any league organizer can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any league's results and points
- Reasonable: Yes
  - Reason: Organizers need the table when their website or app is broken
- Why this specific skill: The table order depends on the exact tie-breakers, and a team with no matches must still be listed
- Could other common skills do it: No
  - Reason: Other common skills do not know the tie-breaker order, such as no head-to-head and alphabetical last, so teams level on points could be ranked differently

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the whole table. The expected lines are computed by standings.py (the student's code) from the results in the prompt or the attached results.csv and the points given. The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every rank line is compared exactly, in order, with all five numbers
- Corner cases: The team name must match exactly, so a curly apostrophe in "St. Jude's" would be rejected. Case 002 needs the team with no matches listed with zeros

Feedback from human on verifiers:

TBA
