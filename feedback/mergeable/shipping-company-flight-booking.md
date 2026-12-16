# [ ] shipping-company-flight-booking

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (pick a flight under an organization's air-travel rules), here a shipping company's policy (no consultants, business only on long or transatlantic trips, at least 7 days ahead, fares up to the lowest plus $100, the company pays up to $30 of a bag fee). The author gets credit**

Author: Swaha Roy (swaharoy)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight booking

Difficulty: TBA
  - Reason: TBA

Skill summary: It books a one-way flight for a shipping company's traveller under the company's air-travel policy from the booking tool's search results, and works out what they pay for a checked bag

Background (non-technical general description): Companies often require employees, guests and consultants to book flights under a corporate air-travel policy that limits cabin class, favors cheaper or preferred fares and sets baggage charges. A travel coordinator would pick the right flight from the booking tool's search results and work out what the traveler pays. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Daniel Okafor on the chartering desk is flying to Reykjavik for the handover of the reefer vessel we just bought, out of JFK on {{+14d>work|%A, %B %-d}}. He's asked for business and he'll have one checked bag. The search is attached. Which one do I book, and does he pay anything for the bag?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one shipping company's own air travel policy, such as no consultants, no charters and its business class rules
    - Why bundle: Anyone at the company who books flights can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any flight booking for a traveller of this company, not just this prompt
- Reasonable: Yes
  - Reason: Picking the right flight from a search under company rules, and knowing what the traveller pays for the bag, is a real need
- Why this specific skill: The business class rule, the 7 day rule and the $30 bag cap are the company's own and are only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know the policy, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision, option and bag payment the prompt asks for. The expected answer is computed by rules.solve in verifiers/rules.py from the case's search_results.csv and the trip facts pasted in each verifier file, and every option tied on the rules is accepted (booking.py:check_answer). The format is in the skill's Output format
- Too vague, what it would miss: Not too vague; the offer id and the bag amount must both match, so a wrong cabin, a non-lowest fare or a wrong bag amount fails
- Corner cases: None found; the dollar amount is written from integer cents, so there is no rounding problem. Lines are only stripped, so "Offer:" with different spacing in the middle would fail

Feedback from human on verifiers:

TBA
