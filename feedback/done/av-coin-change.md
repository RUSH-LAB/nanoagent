# [ ] av-coin-change

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: optimization, coin change

Difficulty: Medium
  - Reason: Each case is an everyday story (cupcake boxes, tents, kitchen cabinets, rugby scores, stamps) that the agent first has to turn into sizes and an exact total, sometimes after converting units such as dollars to cents; then it must find the true fewest pieces, where grabbing the biggest size first often gives the wrong answer, and say clearly when no mix works

Skill summary: Given a few coin or box sizes, it finds the fewest coins or boxes that add up to an exact amount, or says that the amount can't be made

Background (non-technical general description): The coin change problem is a classic puzzle in computer science and everyday planning: reach an exact total using only a few fixed sizes (coins, boxes, packs), as many of each as needed, with the fewest pieces. Some totals cannot be made at all. It turns up in shopping, packing and change-making, and is a standard exercise in algorithms courses

## [ ] Task prompt

- Example: I'm doing cupcakes for the year 3 bake sale, one for every kid, so 101 of them. The bakery only sells boxes of 9, 14 and 20. What's the fewest boxes I can buy?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who needs an exact total from fixed sizes can use it, whether it is coins, boxes, tents or stamps, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of sizes and total
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It makes the agent check every mix and not take the largest size first, and fixes the answer format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks Possible, the piece count and the mix. The fewest count is computed by a dynamic program (coins.py:12-18), and any mix with that count that adds up to the total is accepted (coins.py:73-100). The sizes and totals are written in by hand from each prompt. The format follows the skill's Output format
- Too vague, what it would miss: Not too vague; the count must be the fewest, every size must be one of the given sizes, counts must add up and sizes must sum to the total
- Corner cases: The size lines must be written exactly as 6: 2 (coins.py:82), so 6:2 is rejected, as the skill's example shows. An empty answer block would crash at lines[0] (coins.py:73) instead of failing cleanly

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #63 (aidenvierra, ahv5): av- tasks: add use cases 006 to 010 to each of the five tasks
- Merged: yes
- What changed: cases 006-010 added (use-cases/006-010.json, verifier_006-010.py, files for 006 and 009), each computing EXPECTED with the shared solver (coins.py): 006 1002 decking screws from a supplier's trade price list (Harbour_Fixings_trade_prices_Dec.txt); 007 23 party bags in packs of 6, 10 and 15, which no mix makes; 008 a 13.5 m fence from 90/120/180/240 cm panels (metres to centimetres); 009 1001 exercise books from pack sizes on a saved product page (HTML); 010 31 people in full canoes of 2, 3 and 10 seats. SKILL.md, env/, cases 001-005 and the solver unchanged.
- Review points it touches: Task prompt: five more prompts, two with an attached supplier file (a price list, a saved web page) where the sizes must be read from the file, not the message. Difficulty: the review's reason (an everyday story turned into sizes and an exact total, sometimes after a unit conversion) now also covers sizes read from a file and a case with no exact mix (007).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done (box not ticked) | Still holds: only cases 006-010 were added; SKILL.md, coins.py and 001-005 are unchanged. |
| Task prompt | Natural everyday stories (cupcakes, tents, cabinets, rugby, stamps) | Still natural: "I'm building the back deck this weekend and worked out I need 1002 of the 4.5 by 50 stainless decking screws. Harbour Fixings sent over their trade price list, it's attached." 006 and 009 take the sizes from an attached file (price list, saved product page). |
| Skills | make-change: exact total, fewest pieces, check every mix, one unit, fixed answer format | Unchanged. |
| Verifier | DP in coins.py computes the fewest; any mix of that size summing to the total passes | Unchanged and still code-computed: 006 and 009 now read the sizes from the case's own file by regex (verifier_006.py:11, verifier_009.py:11-12), giving [12, 30, 45, 75] and [3, 7, 25, 40]; 008 converts 13.5 m to 1350 cm. No rule beyond the skill. |
| Use cases | 001-005 | 001-010. In every new case grabbing the largest size first fails: 006 greedy stops 3 short (best 15 packs), 008 30 cm short (best 7), 009 1 short (best 28), 010 1 short (best 6), 007 has no mix. 006 hides the right sizes among other screws (5.0 x 60) and 009 among "Customers also bought" packs. Weakest: 007 repeats 002's role (a small headcount no mix makes) and 010 repeats 002's "every boat/tent full" story. |
| Difficulty | Medium | Medium; the file cases add a reading step and 006/009 have totals over 1000, so mental arithmetic is less likely. |

- Open points from the staff review: the empty-block crash is still open: an `<answer></answer>` block gives `lines == []` (coins.py:56), not None, so `lines[0]` raises IndexError (coins.py:73) instead of failing cleanly. The `6:2` strictness is unchanged (coins.py:82) and matches the skill's example.
- New problems: none. (`./run.sh check task=av-coin-change` could not run here: the worktree has no `.venv`; the EXPECTED values above were computed by importing each verifier.)
- **Suggested decision: done** — the new cases are realistic, each defeats the greedy shortcut or has no mix, and the verifier still computes every answer from the case's own data; the only open item is the small empty-block crash.
