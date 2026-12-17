# [ ] telecommunications-flight-booking-v1

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. It is the same job as alaska-aam60-flight-policy (book a work flight from the fare search under an organization's travel rules, or refuse it), here under AT&T's vendor expense policy, with the same skill form, answer format and solver layout as the other flight-policy tasks staff marked mergeable into it. It brings back telecommunications-flight-booking, which staff dropped as not made fair; this version fixes that (every input the solver reads is in the prompt or the fare search). The author gets credit**

Author: Swaha Roy (swaharoy)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight booking, workplace travel rules

Difficulty: Medium
  - Reason: The policy's air rules are one paragraph (policy.txt:128-135) plus pre-approval (policy.txt:96-98,104-105), but they interact: the alternatives are flights within 2 hours of the original departure and arrival with at most one extra stop, first class is never paid, and business needs a request, a single segment of 8 hours or more and the manager's pre-approval. Each case is a one-day search of 2-7 rows. The PR's Codex pilot got 8/10 right with 11.3 mean tool calls

Skill summary: It books the cheapest compliant one-way flight for a vendor's traveller whose travel AT&T reimburses, from the travel agency's fare search, or refuses with the reasons, following AT&T's Vendor Expense Policy (policy.txt)

Background (non-technical general description): Companies that do contract work for AT&T are reimbursed for their staff's travel only under AT&T's Vendor Expense Policy: travel must be pre-approved by the sponsoring AT&T manager, the fare must be the lowest logical coach fare among the requested flight and close alternatives, first class is never paid and business only on long flights with approval. The vendor's travel coordinator gets a request and the agency's fare search, then books the flight AT&T will reimburse or explains why it can't be booked. The policy is shipped verbatim beside the skill and is not restated in it

## [ ] Task prompt

- Example: Booking for Luis Ortega, one of our field techs on the AT&T fiber contract. He needs Dallas to Atlanta on {{+13d>work|%A, %B %-d}}, and the AT&T project manager sponsoring the work has approved the trip. Luis picked American 1402 at 9:00, landing 12:05. Fare search attached. What should we book so AT&T reimburses it?
  - Note: The date is a placeholder that moves with the run day
- Natural or too structured: Natural
  - Reason: Each prompt reads like a short message to a travel coordinator: the traveller, route, day, the flight they picked, whether the AT&T sponsor approved, and sometimes a cabin wish. No rules or answer format are in the prompt. Every prompt states the sponsor's approval in a similar sentence, a small repeated pattern

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows AT&T's own vendor policy (2-hour alternative window, one extra stop, business only for an 8-hour segment with pre-approval)
    - Why bundle: Any vendor whose travel AT&T reimburses can use it, and it shares the Booked/Refused answer form with the team's other flight-policy skills
- Unique and specific to the task prompt: No
  - Reason: It works for any one-way flight a vendor books for AT&T work, not just these prompts
- Reasonable: Yes
  - Reason: Booking the flight a client's expense policy will reimburse, from an agency's fare search, is a real coordinator job
- Why this specific skill: The 2-hour window around the original flight, the one-extra-stop rule and the 8-hour business rule are AT&T's own and are only in policy.txt
- Could other common skills do it: No
  - Reason: Without the policy the agent doesn't know the window, the stop rule or the business rule, and the run has no internet access

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: rules.solve (verifiers/rules.py:56-71) computes the key from the case's fare_search.csv (booking.py:read_offers) and the trip facts typed in each verifier_0NN.py from the prompt: route, day, original flight, trip approval, business wanted and business approved. Each rule is cited to policy.txt 3.0, 3.1 and 3.4 (rules.py:1-15). It accepts any option tied for cheapest and a refusal's reasons in any order (booking.py:check_answer). I ran the solver for all ten cases (run date 2026-12-16) and checked the keys by hand against the CSVs
- Too vague, what it would miss: Not too vague. The option id must match exactly, so a wrong window, a two-extra-stop routing, a first-class fare or an unapproved business fare fails
- Corner cases: The solver raises on an option exactly 2 hours off or an extra-stop option outside the window (rules.py:44-53), and no case sits on one. It reads the extra-stop routing as also bound by the 2-hour window, a reading the policy leaves open; no case turns on it. Case 005's UA 120 flies exactly 8h 00m, which the policy's "8 continuous hours or more" settles as business. The "Booked"/"Refused" word is compared case-sensitively (booking.py:73,77)

Feedback from human on verifiers:

## Updates from student PRs

### PR #51 (swaharoy, sr112): Five Travel Policy Tasks
- Merged: yes
- What changed: new task folder telecommunications-flight-booking-v1 (skill book-att-vendor-flight with AT&T's handbook as policy.txt; 10 cases; verifiers/rules.py and booking.py). It brings back telecommunications-flight-booking, dropped as not made fair (feedback/unreasonable/telecommunications-flight-booking.md; submissions/invalid.json: the case data never gave every input the reference read). The PR says every input the solver reads is now in the fare search or the prompt: local times, stops, air time, the traveller's original flight and the approvals given. The skill no longer states the rules: SKILL.md says to follow the handbook in policy.txt beside it (the company's real handbook, verbatim), describes the fare search file and defines the answer: one line, Booked: <option id> or Refused: <categories> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT); a refusal lists every category that applies, in any order; any option tied for cheapest is accepted. This departs from the write-task checklist item that the skill states every rule that decides the answer (the PR says so; PR #55 says the team has Prof. Anshumali's approval). The solver raises at a boundary the handbook leaves unsettled (such as exactly 2 hours), so no case sits on one.
- Review points it touches:
  - Decision (drop: not made fair): the PR addresses it by putting every solver input in the case data; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 8/10 right, 11.3 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, nine bookings and one refusal, each on a different rule except two pairs. 001 →04 and 010 →02: a one-extra-stop routing in the window is cheapest (pair repeats the lesson). 002 →03: a two-extra-stop Frontier fare in the window is excluded. 003 →02 and 004 →03: the cheapest fare falls outside the 2-hour window (pair repeats the lesson). 005 →02: business allowed on an exactly 8h 00m segment, and Iberia's 7h 55m business fare doesn't qualify. 006 →03: business wanted on a 9h 15m flight but not approved, so coach. 007 →03: business approved but no single segment reaches 8 hours. 008 →01: first class ($289) below coach ($310) is never reimbursed. 009: Refused: APPROVAL (two nights, sponsor hasn't approved yet). Distractors include refundable fares (001, 010) and non-refundable no-change fares. NO_COMPLIANT_FLIGHT and the other six refusal codes never apply. Weak point: 008's first-class fare below coach on the same flight is unlikely data (files/008/fare_search.csv:2-3), though the prompt raises it naturally. No template beyond the repeated approval sentence. Fares are invented; routes and carriers are plausible, and the policy text is AT&T's
- New problems: (1) The task duplicates alaska-aam60-flight-policy and the team's other flight-policy tasks staff marked mergeable (energy-corporate-flight-booking, shipping-company-flight-booking and others). (2) The skill does not state the rules that decide the answer, which goes against the write-task checklist. The PR says Prof. Anshumali approved this. (3) `./run.sh check task=telecommunications-flight-booking-v1` fails only on the 001-005 count line, as expected for a 10-case task. The earlier drop reason (not made fair) is fixed: every solver input (route, day, original flight and its times, approvals, cabin wish) is in the prompt or the CSV
- **Suggested decision: mergeable** — The cases are sound and computed by code from the real policy, but it is the same book-or-refuse flight job as alaska-aam60-flight-policy, in the same shared format as the other flight tasks staff marked mergeable. Move from new to mergeable (into alaska-aam60-flight-policy).
