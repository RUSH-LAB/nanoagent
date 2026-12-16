# [ ] travel-planning

**Decision: Mergeable into preference-aware-flight-booking, which is being revised. Same job (book travel that fits what the traveller wants), here the hotel and the whole trip's budget added to the flight; as written the hotel is the first one in the list that fits, an invented rule (people choose by price, location or reviews), and the flights and hotels are typed in rather than searched by the agent. The author gets credit**

Author: raha2079
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, trip booking

Difficulty: TBA
  - Reason: TBA

Skill summary: It books the flight the traveller asked for and picks a hotel in the destination city that fits the trip's budget, then reports the booking and its total cost

Background (non-technical general description): Travel planning means choosing a flight and a hotel for a trip within a set budget, as a travel agent or booking assistant does. This task uses a simple fixed rule for picking the hotel, not a search for the best deal

## [ ] Task prompt

- Example: Can you sort out my New York to Paris trip? Budget is 1,800 dollars all in, 3 nights. I want Delta DL 264 at 720 dollars, the Air France AF 23 is 650 but the times are bad. Hotels the agency sent, in the order they listed them: Le Petit Louvre at 280 a night, Hôtel du Marais at 340 a night, Ibis Gare du Nord at 190 a night. Which hotel do I get and what does it all come to?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the agency's own first-fit rule for hotels and keeps the flight the traveller asked for
    - Why bundle: Any traveller or booking assistant can use it, and it can work together with other trip skills
- Unique and specific to the task prompt: No
  - Reason: It works for any trip with a flight, hotels and a budget
- Reasonable: Yes
  - Reason: People do plan a trip inside a budget with a flight they chose
- Why this specific skill: The first hotel that fits, not the cheapest, and the cheapest-hotel fallback are rules of this skill
- Could other common skills do it: No
  - Reason: A general agent would pick the cheapest or best hotel, and only the skill says the first listed hotel that fits wins

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the flight, hotel, nights, total and budget answer the prompt asks for. The expected lines are computed by plan() in trip.py from the flights and hotels typed in each verifier from the prompt, not pasted as an answer. The five-line format is in the skill
- Too vague, what it would miss: Not too vague; it compares all five lines (case ignored) and the line count
- Corner cases: The nightly limit is a float division (trip.py:18), so a price exactly on the limit could be misjudged for amounts that are not exact in binary; the cases here (195.50 against 195.5) are fine. A total written with a thousands comma, such as 1,234.50, is rejected though the prompt does not say. A hotel name with an accent has to match exactly

Feedback from human on verifiers:

TBA
