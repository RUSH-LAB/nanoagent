# [ ] preference-aware-flight-booking

**Decision: Revise. The situation is real (a booker picks the flight and seat that fit a traveller's preferences), but the points out of 100 are invented and the flights are made up. State the preferences as people do, with real trade-offs (a window, no red-eye, up to $150 more for nonstop), and use a saved copy of real search results for each route, so the answer still follows exactly**

Author: Swaha Roy (swaharoy)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: ranking, flight booking

Difficulty: TBA
  - Reason: TBA

Skill summary: It picks the one-way flight and seat that best suit a traveller's stated preferences for seat type, departure time and nonstop travel, from a list of flight search results

Background (non-technical general description): Travel agents and booking assistants have to pick flights that fit what a traveller prefers, such as a window or aisle seat, daytime or overnight travel, and nonstop or connecting flights. The task gives these preferences as points, and asks which flight and seat fit best from an airline search export

## [ ] Task prompt

- Example: Maya Chen needs O'Hare to Heathrow on {{+58d>work|%A, %B %-d}}. I pulled up her traveller profile: window seat 45, overnight departure 30, nonstop 25. The search export is attached, can you pick her flight and seat?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the traveller profile's own points scheme and the search export's column layout
    - Why bundle: Any travel booker can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any traveller profile and any search export
- Reasonable: No
  - Reason: The situation is real, but the points out of 100 are invented and the flights are made up
- Why this specific skill: The scoring, the overnight window, the first departure rule and the fare tie break are defined only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know how the points are scored or how ties are broken, and the run has no source for them

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the flight and seat the prompt asks for. The accepted bookings are computed by rules.py solve from the case's search_results.csv and the profile typed in each verifier, not pasted. It accepts every option and seat that ties on score and fare, as the skill says. The two lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; an option that scores lower or costs more is rejected, and the seat must reach the best score
- Corner cases: The seat word must be capitalized exactly (Window, Aisle, Middle), and extra lines in the block are rejected. A departure at 00:00 to 05:59 would count as daytime, which the skill's wording leaves open. Fares are compared in rounded cents, so equal fares tie correctly

Feedback from human on verifiers:

TBA
