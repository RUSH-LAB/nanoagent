# [ ] dndi-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: Hard
  - Reason: The agent must read a flight search file, compare total journey times against the most direct route, and apply a long chain of rules (train first, cheapest economy route within four hours of the direct one, no more than five colleagues on one flight, premium economy over 6 hours, business only in rare cases, and several price approvals) where small details change the decision

Skill summary: When DNDi's travel desk is asked to book a flight for a colleague, it reads the flight search results and DNDi's travel rules and decides whether to book a flight (and which one), hold it until someone approves, or refuse it; for example, a train under 6 hours must be taken instead, and the cheapest economy route must be booked unless it is four or more hours longer than the most direct one

Background (non-technical general description): DNDi, the Drugs for Neglected Diseases initiative, is a non-profit research and development organization based in Geneva that develops treatments for neglected diseases, with staff and consultants who travel widely. Its travel and reimbursement policy sets what flights the travel desk may book, which need approval first and which must be refused. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Can you sort out Esther Chebet's ticket? She's our Clinical Trial Manager here in Nairobi and needs to be in Johannesburg for the investigators' meeting on 15 February, flying down the day before. Joseph, Mercy, Peter, Lucy and Daniel from her team are already ticketed on the Kenya Airways morning flight, KQ 1460, and she assumed she'd just go with them, but she told me she's happy with whatever the handbook wants. The search is attached.
  - Note: The dates are filled in as a run on 11 December 2026 sees them; the use case writes them as placeholders that move with the run day
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only works for DNDi staff and consultants, under the DNDi Travel and Reimbursement Policy
    - Why bundle: All DNDi travel desk staff can use it, and it can work together with other booking skills
- Unique and specific to the task prompt: No
  - Reason: It works for any DNDi flight booking question
- Reasonable: Yes
  - Reason: A travel desk has to decide whether to book, hold or refuse a ticket under the policy, including the price approvals
- Why this specific skill: Because no general skill knows DNDi's routing margin, class rules, Annex 2 price maxima and approval rules
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the rules: the policy is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offer the prompt asks for. The expected answer is computed by rules.solve from the case's search_results.csv, with the trip facts typed from the prompt into each verifier (the dates follow the run day), not pasted. The Decision and Offer lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the decision exactly and the Offer lines as a set, so a wrong cabin, a wrong routing, booking instead of holding, or an offer line on a refusal is rejected
- Corner cases: The solver raises an error when offers tie on fare, and the check needs every accepted offer listed, so a tie could reject a right one-offer answer, but none of the five cases has a tie. The Annex 2 ceilings are checked only loosely by the solver

Feedback from human on verifiers:

TBA
