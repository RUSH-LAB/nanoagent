# [ ] nebraska-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides whether to book, hold for approval or refuse a flight for a University of Nebraska traveller, picking the right fare from the travel agency's search results under the university's travel policy

Background (non-technical general description): The University of Nebraska is a public university system in the US, and like most large institutions it has a written travel policy for employees travelling on university business. The policy says when airfare is reimbursable, what class of ticket is allowed, and when travel needs approval. The people who need this are travellers and the staff who book and approve their trips

## [ ] Task prompt

- Example: Hannah from the Panhandle center (extension educator) wants to go to a soil health workshop in Chicago, {{+8d>work|%B %-d}}. She'd drive down and fly out of Denver that morning. She told me she doesn't need a new request because her blanket travel authorization for the year covers it, the one Craig and Lori signed. I've attached the search, which one should I get her?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only applies to travellers under the University of Nebraska Travel Policy and its approvers
    - Why bundle: Anyone booking University of Nebraska travel can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any University of Nebraska flight booking question
- Reasonable: Yes
  - Reason: There is a real travel policy and travel staff need to decide whether to book, hold or refuse
- Why this specific skill: Because no general skill will know the policy's rules on approvals, coach fares and outside purchases
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the rules: the policy is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offer the prompt asks for. The expected answer is computed by solve() in verifiers/rules.py from each case's search_results.csv and a trip record typed in from the prompt, and any tied correct offer is accepted. Every format rule it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the decision (BOOK, HOLD or REFUSE) and the exact option id, so the wrong flight or the wrong decision fails
- Corner cases: The skill says a flight must land before the meeting starts but the verifier accepts landing at the exact time (in_time uses <=); no case has such a flight

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #55 (tejassaboo, tss10): Five Travel Policy Tasks (Tejas Saboo)
- Merged: yes
- What changed: SKILL.md rewritten to say only: follow the handbook in policy.txt beside it (added: the organization's real handbook, verbatim), what the search-results file holds, and the answer: one line, Booked: <option id> or Refused: <every reason that applies> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT), the same format as PR #51. The hold outcome is gone. The PR states this departs from the checklist item that the skill states every rule that decides the answer, with Prof. Anshumali's approval, so that a harness can pass the handbook in full or compressed. verifiers/rules.py and booking.py rewritten; contract.py and world.py removed. Cases 001-005 revised, 006-010 added.
- Review points it touches:
  - Decision (mergeable into alaska-aam60-flight-policy): not merged; now shares alaska's answer format and structure.
  - Skills: rules now only in policy.txt (University of Nebraska Travel Policy 2019, 6,241 words).
  - Verifier: new solver; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 10/10 right, 13.9 mean tool calls.
- Your update:
