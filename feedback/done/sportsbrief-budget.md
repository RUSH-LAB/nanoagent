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
