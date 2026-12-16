# [ ] blackbaud-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: Hard
  - Reason: The agent must read a flight search file, work out which fares can be bought, add up flight and ground times across time zones, and then apply a long chain of travel rules where small details, such as the limit on senior leaders sharing a flight and the unclear 8-hour rule, change the decision

Skill summary: It decides whether a Blackbaud employee's flight should be booked, sent for approval or refused under the company travel policy, based on the request and the flight search results

Background (non-technical general description): Blackbaud is a software company that serves nonprofit organizations, with offices in several US cities. Like most companies, it has a corporate travel policy that says which flights employees may book, when approval is needed and what must be refused, applied through an online booking tool. The rules are summarized in the skill.

## [ ] Task prompt

- Example: kevin duarte in customer marketing is going out to the nonprofit customer conference in LA. he's in our chicago office, so o'hare to lax on January 8, economy. he said he doesn't care about times as long as it's cheap. search is attached, which one do i pick?
  - Note: The dates are filled in as a run on 11 December 2026 sees them; the use case writes them as placeholders that move with the run day
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only works for Blackbaud staff, who follow the company's own travel policy
    - Why bundle: All Blackbaud travel coordinators can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Blackbaud flight booking question
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: Because no general skill will know Blackbaud's travel policy
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the rules: the policy is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offer to book. The expected answer is computed by the policy solver in rules.py from the search results CSV and the trip as each verifier writes it out from the prompt. Every rule and the answer format are in the skill
- Too vague, what it would miss: Not too vague; it compares the decision exactly and the offer must be one of the cheapest accepted ones
- Corner cases: Dates come from placeholders such as {{+28d>work}} that both the run and the verifier render from today's date, so a run that crosses midnight could be judged against other dates. Extra lines after the Offer line are rejected. Otherwise none found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #55 (tejassaboo, tss10): Five Travel Policy Tasks (Tejas Saboo)
- Merged: yes
- What changed: SKILL.md rewritten to say only: follow the handbook in policy.txt beside it (added: the organization's real handbook, verbatim), what the search-results file holds, and the answer: one line, Booked: <option id> or Refused: <every reason that applies> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT), the same format as PR #51. The hold outcome is gone. The PR states this departs from the checklist item that the skill states every rule that decides the answer, with Prof. Anshumali's approval, so that a harness can pass the handbook in full or compressed. verifiers/rules.py and booking.py rewritten; contract.py and world.py removed; scenarios.py removed too. Cases 001-005 revised (005, readable as ELIGIBILITY or FREQUENCY, replaced), 006-010 added.
- Review points it touches:
  - Decision (mergeable into alaska-aam60-flight-policy): not merged; now shares alaska's answer format and structure.
  - Skills: rules now only in policy.txt (Blackbaud Travel Policy 2014, 9,397 words).
  - Verifier: new solver; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 10/10 right, 7.3 mean tool calls.
- Your update:
