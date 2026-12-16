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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into alaska-aam60-flight-policy (same job, another organization's rules) | Still holds, more so: the task now has alaska's structure exactly (SKILL.md pointing at a verbatim `policy.txt`, same CSV, same `Booked:`/`Refused:` answer and 8 labels). |
| Task prompt | Natural (case 001: Hannah's Chicago workshop on a blanket authorization) | Natural. New case 006: "Need a flight for Dr. Miriam Castellanos in Public Health. She uses a power wheelchair and has an ADA accommodation plan on file with Kris Lindqvist…": a coordinator's request, not a form. 002 now drops the chair's approval instead of the VC's; 004 and 005 changed only in wording ("8:25 a.m.", "flying from Denver"). |
| Skills | Custom summary of the policy's rules on approvals, coach fares and outside purchases | SKILL.md states no rule: it says to follow `policy.txt` (University of Nebraska Travel Policy, 2019, verbatim), describes the CSV, "cheapest compliant, any tie", and the answer format. It departs from the checklist's "skill states every deciding rule", and the PR says Prof. Anshumali approved that. |
| Verifier | Code: solve() on the case's CSV and a typed-in trip; in_time used `<=` against the skill's "before" | Still code: `rules.solve` on the case's own `search_results.csv` with the facts typed into each verifier (e.g. verifier_008.py:5-6). Each rule cites policy.txt lines (rules.py:1-36), which match the policy (e.g. ADA 118-123, all funding sources 143-144, applicant 684-689). Open readings (arrival buffer 0 or 3 h, coach rate, fewest legs) must all agree, or the solver raises (rules.py:217-219). Rules come from policy.txt, not SKILL.md, by design. |
| Use cases | 001-005 | 001-010. The new policy points are each different: 006 ADA plan calls for nonstop (→ T4M6-U9FW $278 over cheaper connections), 007 Montreal, request filed 40 days ahead, booked 18 days out (→ 4QR5-8MQ2), 008 split funding with the gift account's approver missing (→ Refused: APPROVAL), 009 Puerto Rico not international (→ X9HY-LYPP), 010 job candidate with an itinerary (→ TZJG-W5DN). The CSVs follow one template, though; see new problems. |
| Difficulty | TBA | Easy to medium: the PR's Codex pilot got 10/10 (13.9 mean tool calls). 007, 009 and 010 all resolve to "it's allowed, cheapest available economy". |

- Open points from the staff review:
  - Mergeable into alaska-aam60-flight-policy: still open, not merged. The tasks now share answer format, skill form and solver structure.
  - Corner case, landing exactly at the start time accepted (`<=`): fixed. `in_time` now takes a buffer (rules.py:169-176), solve tries 0 and 180 minutes and raises if they disagree (rules.py:217-219), so no case can turn on it.
  - Agent has no source for the rules: no longer applies. The policy is now `skill/book-nebraska-flight/policy.txt`.
- New problems:
  - The new search results share one template: each of 006-010 has 5 options, one sold-out option cheaper than the answer (HBYG-KLVS, DR93-4P7Z, 9CR8-GPWE, A8XN-YTYD, CXPC-7TGA) and one First/Business copy of a cheaper itinerary (DH5H-8UCZ, 6EYV-ERWM, 9XUZ-CCRB, X7H8-ZRTG, DA9G-AG4Y). The policy question differs per case, but the fare step is the same in every one.
  - 009's prompt settles the only open point itself ("UNO doesn't have any additional sign-off for Puerto Rico"), and the solver needs it (`campus_extra="none required"`, verifier_009.py:5), so the only thing left to decide is that a territory is not International Travel. 007's prompt asks the rule outright ("Is it too late…?"). Both are natural, but both are easier because of it.
  - `./run.sh check task=nebraska-flight-policy` fails only on the expected "exactly 001.json ... 005.json" line.
- **Suggested decision: mergeable** — It is still the alaska task's job with another organization's policy. After the PR it is also structurally identical to alaska (same skill form, answer and solver). The new cases are sound and code-verified but don't change that.
