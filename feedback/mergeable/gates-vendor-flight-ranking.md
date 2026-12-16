# [ ] gates-vendor-flight-ranking

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book a trip under an organization's own travel rules), with the Gates Foundation's vendor policy and one extra step, choosing a hotel under a city's nightly cap and banned list, which the merged task can include. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, vendor travel booking

Difficulty: TBA
  - Reason: TBA

Skill summary: It chooses the flight, the highest cabin allowed and the hotel for a Gates Foundation vendor's trip under the foundation's vendor travel policy, whatever the vendor would prefer

Background (non-technical general description): The Gates Foundation is a large global health and development philanthropy, and it hires outside vendors who sometimes travel on its business. Organisations like it have a vendor travel policy that decides which flights, cabins and hotels they will pay for, whatever the vendor prefers. A travel desk or coordinator applies it when booking. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Here's Dana's note. She's the facilitator from Northbeam running the grantee board retreat:

  "Hi! The retreat in Boston kicks off the morning of December 8, so I'll fly out of Seattle overnight on the 7th, ideally on something leaving around 9:30pm. Any chance of business on the red-eye? I'd love to actually sleep. A lounge pass would be lovely too, and the Four Seasons is right by the venue if that works."

  Flights and Boston hotels attached. What do we book?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the Gates Foundation's own vendor travel policy: its preferred carriers, hotel caps by city and banned hotels
    - Why bundle: Any travel desk booking vendor trips for the foundation can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Gates Foundation vendor trip, not just this prompt
- Reasonable: Yes
  - Reason: A travel desk really has to pick the flight, cabin and hotel under the policy and ignore the vendor's wishes
- Why this specific skill: The preferred carriers, cabin rules, hotel caps and banned hotels exist only in the foundation's policy
- Could other common skills do it: No
  - Reason: The policy is not attached and the run has no internet access, so no common skill knows the rules

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the flight, cabin and hotel the prompt asks for. The expected answer is computed from the case's flight_search.csv and hotels.csv by the solver in verifiers/rules.py (ranking, allowed_cabin, compliant_hotels), with the trip facts pasted from the prompt in each verifier. Every format rule (three lines, option id, the three cabin words, hotel name as exported) is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the option id, the cabin and the hotel name exactly, so a wrong flight, a cabin one step too high or a banned or over-cap hotel is rejected
- Corner cases: None found in the rules (21:00, 05:00 and 300 minutes are handled as the skill states). The preferred carrier is read from the flight number's prefix (booking.py, rules.py PREFERRED_CARRIERS) while the skill names airlines, which only matters for a codeshare row

Feedback from human on verifiers:

TBA
