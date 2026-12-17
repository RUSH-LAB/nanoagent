# [ ] pharma-distributor-flight-booking-v1

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. It is the same job as alaska-aam60-flight-policy (book a work flight from the fare search under an employer's travel rules, or refuse it), here under McKesson's 2006 handbook. Staff already marked the earlier pharma-distributor-flight-booking as mergeable into alaska-aam60-flight-policy and removed it as a look-alike (05c8aa8e6). This version brings it back with a shorter rule set and does not address that decision. The author gets credit**

Author: Swaha Roy (swaharoy)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight booking, workplace travel rules

Difficulty: Easy
  - Reason: The handbook's air rules come down to two: Senior V.P. approval within 7 days of travel, and the lowest fare among flights that arrive within 1.5 hours of the requested time. Each case is a one-day search of 3-6 rows. The agent filters by arrival time and takes the cheapest fare, or refuses for APPROVAL. The PR's Codex pilot got 10/10 right

Skill summary: It books the cheapest compliant one-way flight for a McKesson traveller from the travel agency's fare search, or refuses with the reasons, following McKesson's travel handbook (policy.txt)

Background (non-technical general description): McKesson, a large drug distributor, has a corporate travel policy that requires the lowest available airfare and a Senior V.P.'s approval for tickets booked within a week of travel. A travel coordinator gets a request and the agency's fare search, then books the flight the policy allows or explains why it can't be booked. The rules are in the company's handbook, shipped verbatim beside the skill, and are not restated in the skill

## [ ] Task prompt

- Example: Marcus Lee from the Northeast region is flying Philadelphia to Dallas on {{+15d>work|%B %-d}} for the supplier audit and wants to get in around 11:30 that morning. He mentioned he'd rather not be stuck with a fare he can't change. Search attached. What should we book?
  - Note: The date is a placeholder that moves with the run day
- Natural or too structured: Natural
  - Reason: Each prompt reads like a short chat message to a travel coordinator: a name, a route, a day, a rough arrival time and sometimes a preference (a changeable fare, a nonstop, Delta), with no rules or answer format in the prompt

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one company's own handbook (the 7-day Senior V.P. approval, the lowest fare whatever its restrictions, the 1.5-hour window around the requested arrival)
    - Why bundle: Anyone at the company who books flights can use it, and it shares the Booked/Refused answer form with the team's other flight-policy skills
- Unique and specific to the task prompt: No
  - Reason: It works for any one-way flight booking for a McKesson traveller, not just these prompts
- Reasonable: Yes
  - Reason: Booking the flight a company policy allows from an agency's fare search is a real coordinator job
- Why this specific skill: The 7-day Senior V.P. rule and the 1.5-hour arrival window are McKesson's own and are only in policy.txt
- Could other common skills do it: No
  - Reason: Without the handbook the agent doesn't know the window or the approval rule, and the run has no internet access

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: rules.solve (verifiers/rules.py:38-52) computes the key from the case's fare_search.csv (booking.py:read_offers) and the trip facts in each verifier_0NN.py: origin, destination, day, requested arrival and Senior V.P. approval. It accepts any option tied for cheapest and a refusal's reasons in any order (booking.py:check_answer). Both rules it applies are in policy.txt:7-9. I checked all ten keys by hand against the CSVs
- Too vague, what it would miss: Not too vague. The option id must match exactly, so a wrong window or a fare chosen for its rules, cabin or carrier fails
- Corner cases: The solver raises on a trip exactly 7 days out or an option exactly 90 minutes off (rules.py:41-42,49-50). Ten cases with fixed offsets stay clear of both. It reads "check all flights one and a half hours before and after" (policy.txt:9) as a hard compliance window, a reading the skill doesn't state. The "1.5 hours before and after" also leaves open whether flights outside the window may ever be booked

Feedback from human on verifiers:

## Updates from student PRs

### PR #51 (swaharoy, sr112): Five Travel Policy Tasks
- Merged: yes
- What changed: new task folder pharma-distributor-flight-booking-v1 (skill book-mckesson-flight with McKesson's handbook as policy.txt; 10 cases; verifiers/rules.py and booking.py). It brings back pharma-distributor-flight-booking, which staff removed from tasks/ in 05c8aa8e6 as a look-alike of kept flight-policy tasks and whose review is feedback/mergeable/pharma-distributor-flight-booking.md (mergeable into alaska-aam60-flight-policy). The PR says dollar-general-flight-policy and fsd-africa-flight-policy (both kept by staff) duplicate it and should be dropped; it does not delete them. The skill no longer states the rules: SKILL.md says to follow the handbook in policy.txt beside it (the company's real handbook, verbatim), describes the fare search file and defines the answer: one line, Booked: <option id> or Refused: <categories> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT); a refusal lists every category that applies, in any order; any option tied for cheapest is accepted. This departs from the write-task checklist item that the skill states every rule that decides the answer (the PR says so; PR #55 says the team has Prof. Anshumali's approval). The solver raises at a boundary the handbook leaves unsettled (such as exactly 2 hours), so no case sits on one.
- Review points it touches:
  - Decision: the earlier review (as pharma-distributor-flight-booking) is mergeable into alaska-aam60-flight-policy; the drop as a look-alike is not addressed, the PR argues the other way.
  - Difficulty: PR's Codex pilot 10/10 right, 6.3 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010. Every booking case is the same shape: take the cheapest fare among options arriving within 90 minutes of the requested time. They differ only in the distractor. One group tests "lowest fare whatever the traveller prefers": 002 has basic economy and the traveller wants a changeable fare, 003 has a first-class fare below economy, 006 has a connection when the traveller wants a nonstop, and 009 has a non-Delta fare when the traveller wants Delta. Another group tests the window edge: 001, 005, 007 (85 vs 95 minutes off), 008 (Denver local time) and 010 (arrives after midnight). Only 004 refuses (APPROVAL: manager's OK, no Senior V.P., 4 days out). NO_COMPLIANT_FLIGHT and the other six refusal codes never apply. Weak cases: 003, whose first-class fare ($389) below economy ($412) on the same DL 1890 is unrealistic data (files/003/fare_search.csv:2-3), and 006 and 009, which repeat 002's lesson. Expected answers: 001 →03, 002 →01, 003 →02, 004 Refused: APPROVAL, 005 →02, 006 →02, 007 →01, 008 →04, 009 →02, 010 →02.
- New problems: (1) The task duplicates alaska-aam60-flight-policy and the other kept flight-policy tasks (dollar-general-flight-policy, fsd-africa-flight-policy and others in tasks/). The PR argues those should be dropped instead, but deletes none of them. (2) The skill does not state the rules that decide the answer, which goes against the write-task checklist. The PR says this was approved. (3) `./run.sh check task=pharma-distributor-flight-booking-v1` fails only on the 001-005 count line, as expected for a 10-case task.
- **Suggested decision: mergeable** — It is the same book-or-refuse flight job as alaska-aam60-flight-policy, with a two-rule policy and ten near-identical cheapest-in-window cases. Move from new to mergeable (into alaska-aam60-flight-policy), as staff decided for its earlier version.
