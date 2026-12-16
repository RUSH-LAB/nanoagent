# [ ] uiowa-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides which flight a University of Iowa department should book for a traveller under the university's travel manual, from the trip's facts and the booking tool's search results

Background (non-technical general description): The University of Iowa is a public university whose employees must book travel under the University's Travel Manual, which sets rules on fares, cabins and approvals. A department's travel coordinator uses these rules to decide which flight to book for a traveller. The rules are summarized in the skill
## [ ] Task prompt

- Example: I need to book Daniel Kim (Professor of Physics) to Tokyo for the neutrino physics workshop, which runs {{+44d>work|%B %-d}} to {{+44d>work+2d|%B %-d}}. He'd fly O'Hare to Narita on {{+44d>work-2d|%B %o}}. Our chair, Alan Wu, signed off on business class for him, and Dean Carla Ruiz approved the trip in workflow. Daniel's email: "Business has been approved for this one, so please book it. If it turns out it isn't allowed, coach is fine, I just have to be there." The booking tool's results are attached. What should I book?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only works for University of Iowa travel, under that university's own Travel Manual
    - Why bundle: All departments' travel coordinators at the university can use it
- Unique and specific to the task prompt: No
  - Reason: It works for any University of Iowa flight booking question
- Reasonable: Yes
  - Reason: Coordinators do have to decide what to book under the manual, including approvals and personal legs
- Why this specific skill: The manual's rules on approval, personal legs, coach only and business class are the university's own
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the manual's rules: it is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the option to book, hold or refuse. The expected answer is computed by the solver in rules.py from the case's search_results.csv and the trip facts typed in each verifier from the prompt. The Decision and Offer lines are in the skill
- Too vague, what it would miss: Not too vague; it compares the decision exactly and the offer against every accepted offer
- Corner cases: Ties for the lowest fare are all accepted (booking.py:86). A refusal must have no Offer line, as the skill says. Dates in the CSV and the record move with the run day, so the check relies on the verifier using the same day as the run

Feedback from human on verifiers:

TBA
