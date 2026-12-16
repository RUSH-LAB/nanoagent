# [ ] idi-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides whether to book, hold for approval or refuse a flight for IDI staff under the organisation's travel policy, based on the request and the flight search

Background (non-technical general description): The INTOSAI Development Initiative (IDI) is the capacity-building body of INTOSAI, the international organisation of national audit institutions, and it is based in Oslo, Norway. Like other organisations, it has a travel policy limiting which flights and cabins staff may be booked on and when approval is needed. A travel desk would apply it. The rules are summarized in the skill
## [ ] Task prompt

- Example: Rohan Kapoor (Senior Manager, SAI Governance, in New Delhi) wants the Qatar Airways evening departure from Delhi to Copenhagen via Doha on {{+27d>work|%B %o}}, for the partnership conference, in business. He forwarded me the DG's note on his exemption, which approves business "provided the flight qualifies under the policy". Rohan's words: "If it doesn't qualify, put me in whatever I'm allowed, I can't miss this one."

  Lars signed his travel authority last week. I've attached the search for the {{+27d>work|%o}}. Which ticket do I buy?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the IDI Travel Policy and the booking tool's export format
    - Why bundle: Anyone at IDI who books flights can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any IDI flight booking question
- Reasonable: Yes
  - Reason: A travel coordinator needs to decide whether to book, hold or refuse a ticket under the policy
- Why this specific skill: The policy's cabin exemption rules, the overnight and long flight tests and the hold case when the wording is unclear are only in the skill
- Could other common skills do it: No
  - Reason: The policy is not attached and the run has no internet access, so no common skill knows the rules

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offers the prompt asks for. The expected answer is computed from the case's search_results.csv by the solver in verifiers/rules.py, with the trip facts pasted from each prompt and the dates moved with the run day. The Decision and Offer lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; the decision must match exactly and the Offer lines must be the same set, so booking the wrong cabin or the wrong option is rejected
- Corner cases: The overnight test uses UTC offsets from world.py, which the skill only describes as local clocks, so a flight on a daylight saving boundary could differ. Offer lines are compared as a set, so the order does not matter, as the skill says

Feedback from human on verifiers:

TBA
