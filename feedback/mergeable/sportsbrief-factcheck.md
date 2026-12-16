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

## Updates from student PRs

### PR #105 (haotianxia, hx50): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json with files/ (box_score.json and a recap) and verifiers/verifier_006-010.py added, each using the shared solver; skill, solver and cases 001-005 unchanged. 006 two players with one surname, a line of zeros and a player with no line; 007 a recap that swaps the two scores; 008 every wording of the five comparisons at its boundary; 009 twenty claims from a double-overtime game; 010 a box score from another game than the prompt names
- Review points it touches: Verifier, Corner cases: adds shared surnames (006), swapped scores (007) and comparison boundaries (008). Task prompt: five more prompts; in 010 the prompt says the box score is from Friday's Otters and Wolves game while files/010/box_score.json is Prairie Bison vs Bayou Herons, so every claim is 'not found'
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into sportsbrief-budget; box scores should be looked up by the agent, not attached | Still holds: same job and skill; 006-010 attach every box score too, so the look-up point is unchanged |
| Task prompt | Natural; 001 attaches a real Raptors-Celtics box score | 006 opens "I'm the sports editor at the Ridgemont student paper. Saturday's women's game ended Ridgemont Owls 68, Coastal Tech Mariners 61": natural, own voice per case. Still a numbered claim list with an attached box score |
| Skills | check-claims: comparison words, team = final score only, three labels, `Claim N: label (number)` | Unchanged (`git diff 5e473e8e4 HEAD` touches no skill file) |
| Verifier | factcheck.py + rules.evaluate compute each line from the box score and the claims | Unchanged solver; verifier_006-010 pass the case's file (and GAME=None for JSON boxes, which carry teams and score) to it, so EXPECTED is still computed from the case's own files. No rule beyond the skill |
| Use cases | 001-005, real 2025 NBA games | 001-010. 006 shared surname, zero line, player with no line; 007 recap swaps the scores; 008 every comparison word at its boundary (high school, 32-minute game); 009 20 claims, double overtime (minutes sum to 290 = 5 x 58). Different in substance; sums check out. All five are invented teams and players (realistic, not real data). Weak: 010 |
| Difficulty | TBA | TBA; 006-009 add boundary and swap traps but stay one lookup per claim |

- Open points from the staff review: agent should look up the box score rather than have it attached: still open, every new case attaches it (use-cases/006.json-010.json "files"). Real 2025 NBA data: 001-005 only; 006-010 are fictional (e.g. use-cases/files/009/lynx_foxes_2ot.csv, Harbor Lynx vs Summit Foxes).
- New problems: 010's box score (Prairie Bison vs Bayou Herons, use-cases/files/010/box_score.json) is not the game the prompt names (Otters and Wolves), so all four answers are `not found`: a one-label case whose file exists only to set a trap; a real person would get "wrong file", not a fact-check. Smaller: 007 claim 5 (Harbor Lynx) and 009 claim 20 (Lakeside Cranes) name teams from other cases' files that a writer would not put in this game's story.
- **Suggested decision: mergeable** — the PR adds cases but not a new job; the task still belongs merged into sportsbrief-budget, and on merge 010 should be dropped or replaced by a case with the right game's box score.
