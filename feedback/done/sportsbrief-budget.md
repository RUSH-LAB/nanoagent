# [ ] sportsbrief-budget

Author: Haotian Xia (haotianxia)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, news briefing

Difficulty: Easy
  - Reason: Count each snippet's words, then compare every combination that fits; the traps are that the most important item or the best importance per word is not always in the best set, an item longer than the budget, and the tie rules (fewest words, then the smaller item numbers)

Skill summary: An editor has a list of candidate news snippets for a short sports brief, each with a word count and an importance score from 1 to 10, and room for only so many words; it picks the combination of snippets that fits the room with the highest total importance, which is not always the one with the single most important item; for example, in an 18-word push alert, two smaller items (importance 9 and 5) beat the 10-point coaching story that would fill the space alone

Background (non-technical general description): Sports desks at news organizations assemble short briefs from many candidate snippets, each rated by an editor for importance, and the brief only has room for so much text. Choosing the best set of snippets that fits the space is a version of the classic knapsack problem

## [ ] Task prompt

- Example: Here are this weekend's candidate items for the Gulf Coast league newsletter, with the editor's importance (1 to 10) in brackets. The weekend brief has room for 60 words. Which items should go in to get the most importance?

  1. (8) Harbor Lynx 103, Lakeside Cranes 97: Okafor 28 points.
  2. (8) Bayou Herons 95, Delta Otters 90: Herons move into a tie for first place with the Lynx.
  3. (7) Summit Foxes 91, Prairie Bison 88: Lindqvist 26 points, the Foxes' fourth straight win.
  4. (5) Ridge Wolves 99, Canyon Hawks 96: the Wolves' second win of the season.
  5. (9) Bayou Herons at Harbor Lynx on Saturday was postponed by the storm. the league will announce a new date on Monday, and the teams' head-to-head record stays 1-1 until then.
  6. (6) Rosa Quintero is listed as available for Sunday after missing two games with a sore ankle.
  7. (4) Delta Otters 100, Lakeside Cranes 94 in the rescheduled game.
  8. (3) Teo Lindqvist was fined for a late technical foul on Friday.
  9. (1) The league's annual fan vote opens Monday.
  10. (6) Mara Okafor is listed as available for Saturday's game after a week with a bruised knee that kept her out of two games and limited her to 22 minutes on Wednesday.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who fills a newsletter, radio read or push alert with a word limit can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any list of snippets with importance scores and a budget
- Reasonable: Yes
  - Reason: Fitting the most important news into a limited space is a real editing need
- Why this specific skill: It fixes how size is counted (whitespace words), the tie rules and the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the set the prompt asks for. The expected answer is computed in verifiers/brief.py by trying every combination on the snippets pasted in each verifier file, with the skill's tie rules. The three line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the item list, the words and the importance exactly, so a set that is near the best fails
- Corner cases: Cases 004 and 005 call the budget "tokens", which the skill says to count as whitespace words, and a real person might mean model tokens. The snippets in the verifier are copies of the prompt text, so they must stay in sync. None found otherwise

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #105 (haotianxia, hx50): Tasks (hx50, sz128): cases 006-010 for nine kept tasks, and sportsbrief-schedule, a new task
- Merged: yes. ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task); check with its case list widened to 001-010 in memory passes every check, all 10 cases; uv run ruff check . passes
- What changed: use-cases/006-010.json and verifiers/verifier_006-010.py added, each using the shared solver; skill, solver and cases 001-005 unchanged. 006 nothing fits; 007 a tie broken by fewest words; 008 a tie broken by item numbers; 009 everything fits; 010 fourteen snippets where greedy picks miss the best set
- Review points it touches: Verifier, Corner cases: adds both tie-breaks (007, 008), an empty selection (006) and a case where greedy fails (010); in 009 the budget (about 150 words) is over twice the 68 words of all six items, so only the word count can be wrong. Task prompt: five more prompts
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: PR #105 only adds cases 006-010 and their verifiers; skill, brief.py and 001-005 are unchanged. |
| Task prompt | Natural; snippets with importance pasted, budget in words (004, 005 say "tokens") | Natural: "The ribbon board at Harbor Arena has half its panels out tonight, so I only have room for 6 words." (006); the others are a club email, school announcements, an alumni magazine and a newspaper notes column, all budgets in words. |
| Skills | Whitespace words, every combination, ties by fewest words then item numbers, three line answer | Unchanged. |
| Verifier | brief.py tries every combination on snippets copied from the prompt | Same code; for every new case SNIPPETS equal the prompt's numbered lines exactly (checked by parsing each prompt). No rule beyond the skill. |
| Use cases | 001-005 | 001-010, each different in substance: 006 nothing fits (shortest is 7 words, budget 6); 007 three sets reach 15, {3,4,5} wins on 28 words; 008 {1,3,4} and {2,5} tie on 11 and 30 words, item order decides; 009 everything fits (68 of 150 words); 010 fourteen snippets, best {1,2,3,5,7,8} = 45 in 80 words. 009 is the weakest: no choice to make, only the word total can be wrong. |
| Difficulty | Easy | Still easy; the new cases add the empty brief, both tie rules and whitespace counting of "&" and "—". |

- Open points from the staff review: "tokens" in 004/005 may be read as model tokens: still open there, but no new case uses the word. Snippets copied into the verifiers must stay in sync with the prompts: still true by construction, and all five new copies match.
- New problems: case 010's verifier docstring says picking by importance or by importance per word "both miss the best selection" (`tasks/sportsbrief-budget/verifiers/verifier_010.py:1`), but greedy by importance per word gives {2,3,4,5,7,8,14}, also 45 importance in 80 words; it loses only on the item-number tie rule, so 010 tests the same tie-break as 008, not greedy failure. Case 010 also turns on the skill's whitespace rule: "&" (item 3) and "—" (item 13) count as words; a reader who skips them gets {1,2,3,4,7,8} = 46, a wrong answer. This follows the skill's stated rule, so it is a fair instruction-following trap, not a bug. `./run.sh check task=sportsbrief-budget` reports only the expected 001-005 count line.
- **Suggested decision: done** — The new cases are natural, verified by the unchanged deterministic solver, and cover the empty brief and both tie rules; only the 010 docstring overstates what the case tests.
