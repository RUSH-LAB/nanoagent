# [ ] dollar-general-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides whether to book, hold for approval or refuse a Dollar General traveller's flight under the company's travel policy, based on the request and the flight search results

Background (non-technical general description): Dollar General is a large US discount retail chain whose employees, from store staff to corporate officers, sometimes fly on company business under a corporate travel policy. Such a policy sets which flights, cabins and extras are allowed for whom and when approval is needed. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Calvin Shaw in Real Estate (Store Support Center) is doing new-site visits around Dallas and needs Philadelphia to DFW on {{+35d>work|%B %o}}, economy. He said he'd like to be wheels up around 8 in the morning so he has the afternoon for the sites. Angela Moss, his senior manager, approved the trip. Fares are attached, which flight should he be on?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows Dollar General's own travel and corporate card policy, such as the officer approvals, the two hour window and the limits per flight
    - Why bundle: Any traveller or travel desk at the company can use it, and it can work together with other booking or expense skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Dollar General flight booking question, not just this prompt
- Reasonable: Yes
  - Reason: Travel desks have to apply a written policy to every booking, and the skill decides whether to book, hold or refuse
- Why this specific skill: The decision depends on Dollar General's own policy, which is specific to this company
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the rules: the policy is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offer the prompt asks for. The expected answer is computed by the solver in verifiers/rules.py from the case's search_results.csv and the facts of the message (the RECORD in each verifier), not pasted. The Decision and Offer lines it enforces are in the skill's Output format (booking.py check_decision)
- Too vague, what it would miss: Not too vague; it compares the decision exactly and the offer to the cheapest ones the rules allow. It does not read the explanation, so a right answer with wrong reasons passes
- Corner cases: When fares tie, every tied cheapest offer is accepted, which is right. For a hold with two possible fares, the business and the economy offer are both accepted. The dates move with the run day, so a case that sits near a 7 or 14 day edge depends on the run date

Feedback from human on verifiers:

TBA
