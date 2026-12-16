# [ ] shipping-company-flight-booking

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (pick a flight under an organization's air-travel rules), here a shipping company's policy (no consultants, business only on long or transatlantic trips, at least 7 days ahead, fares up to the lowest plus $100, the company pays up to $30 of a bag fee). The author gets credit**

Author: Swaha Roy (swaharoy)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight booking

Difficulty: TBA
  - Reason: TBA

Skill summary: It books a one-way flight for a shipping company's traveller under the company's air-travel policy from the booking tool's search results, and works out what they pay for a checked bag

Background (non-technical general description): Companies often require employees, guests and consultants to book flights under a corporate air-travel policy that limits cabin class, favors cheaper or preferred fares and sets baggage charges. A travel coordinator would pick the right flight from the booking tool's search results and work out what the traveler pays. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Daniel Okafor on the chartering desk is flying to Reykjavik for the handover of the reefer vessel we just bought, out of JFK on {{+14d>work|%A, %B %-d}}. He's asked for business and he'll have one checked bag. The search is attached. Which one do I book, and does he pay anything for the bag?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one shipping company's own air travel policy, such as no consultants, no charters and its business class rules
    - Why bundle: Anyone at the company who books flights can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any flight booking for a traveller of this company, not just this prompt
- Reasonable: Yes
  - Reason: Picking the right flight from a search under company rules, and knowing what the traveller pays for the bag, is a real need
- Why this specific skill: The business class rule, the 7 day rule and the $30 bag cap are the company's own and are only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know the policy, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision, option and bag payment the prompt asks for. The expected answer is computed by rules.solve in verifiers/rules.py from the case's search_results.csv and the trip facts pasted in each verifier file, and every option tied on the rules is accepted (booking.py:check_answer). The format is in the skill's Output format
- Too vague, what it would miss: Not too vague; the offer id and the bag amount must both match, so a wrong cabin, a non-lowest fare or a wrong bag amount fails
- Corner cases: None found; the dollar amount is written from integer cents, so there is no rounding problem. Lines are only stripped, so "Offer:" with different spacing in the middle would fail

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #51 (swaharoy, sr112): Five Travel Policy Tasks
- Merged: yes
- What changed: skill book-company-flight rewritten (rules moved out into policy.txt, Pitney Bowes' handbook); verifiers/rules.py and booking.py rewritten, contract.py removed; the refusal of consultants (the handbook covers contractors) and the bag-fee rule removed from the solver as not in the handbook; cases 001-005 adjusted; cases 006-010 added. The skill no longer states the rules: SKILL.md says to follow the handbook in policy.txt beside it (the company's real handbook, verbatim), describes the fare search file and defines the answer: one line, Booked: <option id> or Refused: <categories> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT); a refusal lists every category that applies, in any order; any option tied for cheapest is accepted. This departs from the write-task checklist item that the skill states every rule that decides the answer (the PR says so; PR #55 says the team has Prof. Anshumali's approval). The solver raises at a boundary the handbook leaves unsettled (such as exactly 2 hours), so no case sits on one.
- Review points it touches:
  - Decision (mergeable into alaska-aam60-flight-policy; its summary of the rules, no consultants and up to $30 of a bag fee, no longer holds): the consultant and bag-fee rules are gone.
  - Skills: the rules are now the handbook's, not restated in SKILL.md.
  - Verifier: new solver; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 10/10 right, 11.5 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into alaska-aam60-flight-policy (same job: pick a flight under an organization's air rules). | Still holds, more so: the skill is now the shared team template (policy.txt + Booked/Refused line), near word for word the alaska-aam60 SKILL.md; only the handbook (Pitney Bowes) and the CSV columns differ. |
| Task prompt | Natural; one-way flight plus "does he pay anything for the bag?". | Still natural, bag question dropped and date windows narrowed to one day. 006: "Can you book Tomás Rivera from fleet engineering to Lima for the vessel survey? He leaves Miami on … and asked for business since it's a long flight." 004 now gives the answer away: "Her consulting agreement doesn't bring her under our travel policy." The maritime framing (reefer vessels, dry dock, naval architects) does not fit Pitney Bowes, a mailing company. |
| Skills | Stated the company's rules itself (no consultants, business >6h or transatlantic, 7 days ahead, lowest +$100, $30 bag cap). | States no rules: SKILL.md says follow `policy.txt` (Pitney Bowes T&E handbook, verbatim), book the cheapest compliant option, and defines the Booked/Refused line with 8 reason codes. Departs from the write-task "skill states every rule" item (PR says approved). |
| Verifier | rules.solve from the CSV + trip facts in each verifier; ties accepted. | Same shape, smaller solver (rules.py:57-69): coverage, no charter, business only if wanted and transatlantic or international >6h, else cheapest Economy, else NO_COMPLIANT_FLIGHT. Offers are read from the case's CSV; covered/international/transatlantic/wants_business are typed by hand in each verifier_0NN.py. Every rule it applies is in policy.txt:127,153-157. |
| Use cases | 001-005 | 001-010. All ten are one shape: cheapest option in the allowed cabin, with a charter, first-class or longer connection as distractor. 006 repeats 002 (MIA, six-hour boundary not met → coach); 010 repeats 001+005 (transatlantic business; covered contractor; cheapest business connects); 008 repeats 002's cheaper-charter trap. Only 004 (ELIGIBILITY) and 009 (NO_COMPLIANT_FLIGHT) refuse; FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL and DESTINATION never apply. Weakest: 004 (prompt states the refusal), 006 and 008 (near-duplicates). |
| Difficulty | TBA | Lower than before: no bag-fee arithmetic, no multi-day window or 7-day rule; one day's search of 3-9 rows. PR's Codex pilot 10/10. |

- Open points from the staff review: the review raised none beyond the merge decision; the decision's summary of the rules (no consultants, $30 bag) is now outdated — consultants are refused only via ELIGIBILITY when the prompt says the agreement does not cover them (004.json), and the bag rule is gone from the solver (rules.py:1-13) though still in policy.txt:129. The "Offer:" spacing corner case is gone; booking.py:61-67 now strips around ":" and ",".
- New problems:
  - 003 rests on a handbook conflict: policy.txt:155 says first class is never reimbursed, policy.txt:273 lists it as non-reimbursable only "by anyone other than an SMT member"; a VP may be SMT. The answer (coach, 01) still follows from policy.txt:153 (coach within the U.S.), so the key is right, but the case docstring's "first class is never reimbursed" is not what the handbook says.
  - 004 hands the agent the decision in the prompt, so the case tests nothing but the answer format.
  - Case 005 keeps "Carry-on only", a leftover of the removed bag question (harmless).
  - `./run.sh check task=shipping-company-flight-booking` reports only the expected "exactly 001.json ... 005.json" problem.
- **Suggested decision: mergeable** — same job as alaska-aam60-flight-policy and the other team flight-policy tasks, now with the identical skill template; the ten cases add no rule those tasks lack and repeat each other (006≈002, 010≈001+005).
