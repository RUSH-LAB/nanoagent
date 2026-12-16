# [ ] sportsbrief-standings

**Decision: Mergeable into group-stage-standings, which is kept. Same job (build a standings table from match results and rank it with tie-breaks), here a basketball-style league with winning percentage, games behind and point differential instead of a soccer group's points, with games after the date left out and teams that played different numbers of games. In the merged task the person only asks for the standings of a real league and the agent finds the schedule and results itself; real users do not attach a schedule export. The author gets credit**

Author: Haotian Xia (haotianxia)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, sports standings

Difficulty: TBA
  - Reason: TBA

Skill summary: It builds a league's standings up to a given date from its schedule and results, with each team's record, winning percentage, games behind and point differential

Background (non-technical general description): League standings are the familiar table in sports that ranks teams by their results, with win-loss records, winning percentage, games behind the leader and point differential. Sports desks and league websites compute them from the schedule and the scores of games played so far

## [ ] Task prompt

- Example: Writing the Gulf Coast league recap. Can you give me the standings through {{-4d|%B %-d}}? I've attached the season's schedule with results.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill follows this league's own ranking rules (exact share of games won, then point differential, then team name) and reads the schedule in a set CSV layout
    - Why bundle: Any league organizer or sports writer with a schedule of results can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any league's standings question, not just this schedule
- Reasonable: Yes
  - Reason: Organizers and writers really need standings from a schedule, with ties settled the same way every time
- Why this specific skill: The tie-break order and the games-behind rule come from the skill, so the table comes out the same for everyone
- Could other common skills do it: No
  - Reason: Other skills would guess at the tie-breaks and the rounding, and the rules exist only in this skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the standings the prompt asks for. The expected lines are computed from the case's schedule.csv by a solver (standings.py answer), with the through date taken from the prompt. The line format, the three-decimal rounding, the GB figure and the signed differential are all stated in the skill's Output format
- Too vague, what it would miss: Not too vague; every team's line is compared exactly, so a wrong rank, record, percentage, GB or differential is rejected
- Corner cases: None found; no case has a tied score, and a team with no games, ties on record and the rounded-percentage trap are handled in standings.py. Only whitespace is normalized

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #105 (haotianxia, hx50): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/ and verifiers/verifier_006-010.py added, each using the shared solver; skill, solver and cases 001-005 unchanged. 006 the day before the season (no scores, every team 0-0); 007 a 16-game season where 13-3, 9-7, 5-11 and 1-15 round half up; 008 a sheet out of date order with two rescheduled games; 009 a twelve-team conference with games to make up; 010 an opening weekend led by a 1-0 team
- Review points it touches: Verifier, Corner cases: adds half-up rounding of win percentages (007) and out-of-order and rescheduled games (008); 006 has no scores, so any approach gives every team 0-0 in name order and only the 0-0 formatting is tested. Task prompt: five more prompts
- Your update:
