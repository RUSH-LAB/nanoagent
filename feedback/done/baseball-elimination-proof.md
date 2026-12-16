# [ ] baseball-elimination-proof

Author: Jack Dzialo (jackdzi)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, sports standings

Difficulty: Hard
  - Reason: The agent must parse a messy schedule with played, postponed, made-up and cancelled games, count wins and remaining games per team, then test every group of rivals with an exact strict comparison; it is easy to double count a postponed game or miss an elimination that only a group shows

Skill summary: From a league's results so far and the games still to play, it works out which teams in a division can no longer finish first, even if they win every remaining game, and names the rival teams that block each one

Background (non-technical general description): Late in a season, fans and league organizers want to know which teams are "out of the race": teams that can't finish first however the remaining games go. The simple check is whether a team, winning all its remaining games, still ends behind some rival. A team can also be out in a less obvious way: two rivals still have to play each other, and whichever wins will pass the team. So the check has to look at groups of rivals, not just one at a time. The rules for reading the league's schedule are summarized in the skill

## [ ] Task prompt

- Example: Can you tell me which North teams are mathematically out of first place now? I want to put it in this week's league newsletter. I've attached the team list and the schedule export from the league site.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who runs a sports league or writes a league newsletter can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any division of any league that exports the same files
- Reasonable: Yes
  - Reason: League organizers and players want to know who is out of the race
- Why this specific skill: It gives the agent a clear test for "out", including the less obvious case where a group of rivals blocks a team, and says how to count postponed and cancelled games
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks which teams of the asked division are alive or eliminated, with a proof. The expected answer is computed from teams.csv and schedule.csv by a max-flow solver in division.py, and the agent's own group is checked against the same data (race.py:76-93). The line format and any proving group are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares each team's alive or eliminated status exactly and checks the proof group's bound is strictly above the team's best finish
- Corner cases: Lines are matched with a regex on ": ", so a team name containing a colon or a comma would break it. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #99 (jackdzi, jd125): add cases 006-010 for baseball-elimination-proof, chord-chart-transpose, crossword-grid-numbering, degree-audit-checker, secret-santa-matcher
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/006-010/ (teams.csv, schedule.csv) and verifiers/verifier_006-010.py added, each calling the shared race.py on the case's files; skill, solver and cases 001-005 unchanged. 006 North: the Sandpipers out only because a pair of rivals' combined bound is 12.5 against their best of 12 (exact comparison, no rounding); 007 South: games against the Comets themselves don't count toward the rivals, the Comets are alive; 008 South with two weekends left: a postponed game already made up is not still to play, four of six teams out; 009 an 8-team North where only a group of four or more rivals proves the Anglers out; 010 the Ferrets finished tied for most wins but are eliminated because two rivals still play each other
- Review points it touches: Verifier, Corner cases: adds a fractional bound compared exactly (006), a made-up postponed game (008), a proof that needs four rivals (009) and a team tied for the lead yet eliminated (010). Task prompt: five more prompts
- Your update:
