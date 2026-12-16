# [ ] binge-watch-planner

Author: Chloe (chloep23)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, TV watching

Difficulty: Medium
  - Reason: The work is stepping through the free-time slots by hand, fitting each episode whole into a slot and stopping a show when it would end after it leaves; a short script or careful hand count does it, but the order of the leaving check, the slot edges and midnight days are easy to get wrong

Skill summary: Given the shows someone wants to watch, in order, and their free time this week, it works out which episodes they will watch each day, and which shows they will finish or miss

Background (non-technical general description): People often have a list of shows to catch up on but only a few free evenings, and a show may be removed from the streaming service on a certain day. Episodes have different lengths, and an episode only gets watched if it fits whole into a free block of time. So it is not obvious how far they will get, and whether they will finish a show before it disappears. The exact planning rules are summarized in the skill

## [ ] Task prompt

- Example: Can you plan my TV for this week? I want to get through Glass Harbour first, then The Ninth Kitchen, then Saltmarsh. Glass Harbour has episodes 7 to 10 left, 45, 60, 50 and 40 minutes long, and it leaves the service on Tuesday at 9pm. The Ninth Kitchen is three episodes of 30, 30 and 60 minutes, and Saltmarsh is two, 25 and 50 minutes. I'm free Monday from 7 to 7:45pm and again from 8 to 9pm, Tuesday 8 to 9pm at my sister's and then 9 to 10pm once I'm home, Wednesday night from 11pm until 12:40am, Friday 7 to 8pm and Saturday 10 to 11am. What do I end up watching each day?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who watches shows in their free time can use it, and it can work together with calendar or planning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any watch list and set of free slots
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It turns a watch list and a week of free time into a day-by-day plan, and says which shows get finished
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the plan for each day and how each show ends up. The expected answer is computed by a simulation in rules.py from the shows and free time as each verifier writes them out from the prompt. Every rule and the line format are in the skill
- Too vague, what it would miss: Not too vague; it compares all seven day lines and every show line exactly
- Corner cases: Slots that cross midnight (case 001 Wednesday, case 004 Friday) test the new-day rule, and the code handles them as the skill says. Otherwise none found

Feedback from human on verifiers:

TBA
