# [ ] ipa-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides which flight to buy for an IPA traveller under the organisation's global travel manual, or whether the request should be held for approval or refused

Background (non-technical general description): Innovations for Poverty Action (IPA) is a research and policy nonprofit that tests programmes meant to reduce poverty, with offices in many countries. Its Global Travel Manual sets rules on which flights and cabins staff may be booked on and when approvals are needed. A travel desk or booking agent would apply them. The rules are summarized in the skill
## [ ] Task prompt

- Example: Faith from our Kenya office needs to fly Nairobi to Johannesburg on {{+37d>work-1d|%-d %B}} for the partner workshop that starts the next morning at 9. Samuel (her supervisor) signed her travel request yesterday. The Country Director is travelling and hasn't looked at it yet. Search results attached, what should I do?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the IPA Global Travel Manual and the booking tool's export format
    - Why bundle: Anyone at IPA who books flights can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any IPA flight booking question
- Reasonable: Yes
  - Reason: A travel coordinator needs to decide which fare to buy, hold or refuse under the manual
- Why this specific skill: The manual's approval, fare, upgrade and Fly America rules, including the unclear most direct and expeditious wording, are only in the skill
- Could other common skills do it: No
  - Reason: The manual is not attached and the run has no internet access, so no common skill knows IPA's rules

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offer the prompt asks for. The expected answer is computed from the case's search_results.csv by the solver in verifiers/rules.py, with the trip facts pasted from each prompt and the dates moved with the run day. When the rules allow several offers, any one is accepted as the skill says. The Decision and Offer lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; the decision must match exactly and the offer must be one of the allowed ones, so a dearer fare or an unapproved booking is rejected
- Corner cases: A reply that names two offers is rejected even if one is right, while the skill asks for one. The solver raises an error for an arrival within three hours of the work start (rules.py:191), which the skill does not mention, so those cases are avoided by design

Feedback from human on verifiers:

TBA
