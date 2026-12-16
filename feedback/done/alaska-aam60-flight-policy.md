# [ ] alaska-aam60-flight-policy

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: Hard
  - Reason: The agent must read the flight search and weigh a long list of policy rules (approvals, fare class, arrival time, day-before and day-after limits, grant carriers, certificates) to decide book, refuse or hold and pick the exact option; many conditions interact and the manual's open wording invites wrong calls

Skill summary: It decides whether a State of Alaska employee's flight should be booked, refused or held, and which flight and cabin the state will pay for under the state's travel policy

Background (non-technical general description): AAM 60 is the travel chapter of the State of Alaska's Administrative Manual, which sets the rules for state employees' official travel, including how flights are booked and paid for. Agency travel coordinators and employees need to apply it when booking a trip. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Hi! Could you help me book a flight for Megan Tran, one of our fisheries biologists here in Anchorage? She's going to the Pacific Salmon Commission panel meetings in Vancouver and flies down Wednesday January 20. The opening session is at 6 that evening. The trip is paid from our federal salmon grant, and the agency, the deputy commissioner and the Governor's office have all signed off. I've attached what the booking tool found for the 20th. Which one should I buy?
  - Note: The dates are filled in as a run on 11 December 2026 sees them; the use case writes them as placeholders that move with the run day
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only works for employees of the State of Alaska
    - Why bundle: All employees of the State of Alaska can use it
- Unique and specific to the task prompt: No
  - Reason: It works for any State of Alaska flight booking question
- Reasonable: Yes
  - Reason: There is a travel chapter of the State of Alaska's Administrative Manual. The skill basically tells the agent to decide whether to book, refuse or hold a ticket, so that it satisfies both the user's needs and the constraints in the manual
- Why this specific skill: Because no general skill will know the specific rules
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the rules: the manual is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the Decision and the Option code the prompt asks for. The expected answers come from the answer key rules.solve run on the case's search_results.csv, with the trip facts and sign-offs written in by hand from the prompt (booking.py:134-140), and the dates move with the run day. The answer format is the skill's Output format. Case 001 treats the 6 pm opening session as an arrival deadline of 18:00, which the prompt only implies
- Too vague, what it would miss: Not too vague; it compares the Decision line and the Option code exactly. Where the skill allows two readings of the routing rule, it accepts either option (booking.py:140)
- Corner cases: Lines are compared case sensitively after collapsing inner spaces (booking.py:156), so Decision: Book would be rejected although the meaning is right. A hold must name the held fare, so naming no option on a hold fails. None other found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #55 (tejassaboo, tss10): Five Travel Policy Tasks (Tejas Saboo)
- Merged: yes
- What changed: SKILL.md rewritten to say only: follow the handbook in policy.txt beside it (added: the organization's real handbook, verbatim), what the search-results file holds, and the answer: one line, Booked: <option id> or Refused: <every reason that applies> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT), the same format as PR #51. The hold outcome is gone. The PR states this departs from the checklist item that the skill states every rule that decides the answer, with Prof. Anshumali's approval, so that a harness can pass the handbook in full or compressed. verifiers/rules.py and booking.py rewritten; contract.py and world.py removed. Cases 001-005 revised (prompts and search results), cases 006-010 added; 008's prompt no longer names the Fly America rule.
- Review points it touches:
  - Decision (done, released): the released task's skill, answer format and cases change.
  - Skills: the review says the agent has no source for the rules since the manual is not attached; the manual (Administrative Manual 60, 10,574 words) is now in the skill folder as policy.txt and the skill restates no rule.
  - Verifier: new solver and answer format (no hold); check passes on 10 cases and 366 run dates.
  - Difficulty (hard): PR's Codex pilot 10/10 right, 12.6 mean tool calls.
- Your update:
