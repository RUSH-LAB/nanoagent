# [ ] energy-corporate-flight-booking

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book or refuse a work flight from the flight search under an employer's travel rules), here a home-visit flight under an energy company's assignment policy; it can be merged into one task with several policies later. The author gets credit**

Author: Swaha Roy (swaharoy)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides whether an energy-company employee on a temporary domestic assignment can have a round-trip flight home under the assignment policy, booking the one allowed option or giving the policy's reason for refusing

Background (non-technical general description): Energy companies often send employees on temporary assignments away from home, and their assignment policies usually allow paid trips home at set intervals. Travel and mobility teams decide whether a requested home-visit flight fits the policy, which depends on the employee's family and housing situation. The rules are summarized in the skill
## [ ] Task prompt

- Example: Morgan Alvarez wants to go home to Denver for a long weekend, flying out of Houston (IAH) on {{+14d|%B %-d}} and back on the {{+17d|%o}}. Morgan's manager has signed off. Some background: Morgan has been on the Houston assignment since {{-119d|%B %-d}} and it ends {{+153d|%B %-d}}. The family stayed in Denver, where they're still renting, about 1,035 miles by road. Morgan's last trip home left on {{-5d|%B %-d}}. The fare search I ran this morning is attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one energy company's own temporary assignment policy for home visits
    - Why bundle: Any employee on a temporary assignment or their travel coordinator can use it
- Unique and specific to the task prompt: No
  - Reason: It works for any home visit request on a temporary assignment
- Reasonable: Yes
  - Reason: Employees on assignment ask for home visits and someone has to check the policy and book the fare
- Why this specific skill: The nine refusal rules and the fare rule are specific to this company's policy
- Could other common skills do it: No
  - Reason: The policy exists only in the skill, so the agent could not know its limits or refusal codes

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the booking or refusal the prompt asks for. The expected answer is computed by the solver in verifiers/rules.py from the case's fare_search.csv and the facts of the message, not pasted. The Booked and Refused lines are in the skill's Output format
- Too vague, what it would miss: Not too vague; it needs the exact refusal code or one of the cheapest qualifying option ids (booking.py check_answer)
- Corner cases: Tied cheapest options are all accepted, which is right. The facts typed from the prompt (dates, miles) are entered by hand in each verifier. The days are counted from the run day, so a case on the 14 day edge relies on the run date

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #51 (swaharoy, sr112): Five Travel Policy Tasks
- Merged: yes
- What changed: skill book-home-visit rewritten (rules moved out into policy.txt, Chevron's handbook); verifiers/rules.py and booking.py rewritten, contract.py removed; the assignment-window rule and counting a first visit from the assignment start removed from the solver as not in the handbook; cases 001-005 prompts and fares adjusted; cases 006-010 added. The skill no longer states the rules: SKILL.md says to follow the handbook in policy.txt beside it (the company's real handbook, verbatim), describes the fare search file and defines the answer: one line, Booked: <option id> or Refused: <categories> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT); a refusal lists every category that applies, in any order; any option tied for cheapest is accepted. This departs from the write-task checklist item that the skill states every rule that decides the answer (the PR says so; PR #55 says the team has Prof. Anshumali's approval). The solver raises at a boundary the handbook leaves unsettled (such as exactly 2 hours), so no case sits on one.
- Review points it touches:
  - Decision (mergeable into alaska-aam60-flight-policy): not addressed as a merge; the task stays separate, now with the same answer format as the other travel tasks of PR #51 and #55.
  - Skills: the rules are now the handbook's, not restated in SKILL.md.
  - Verifier: new solver; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 9/10 right, 5.3 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into alaska-aam60-flight-policy (same book-or-refuse job under an employer's travel rules) | Still holds: the task stays separate, and now even shares the answer format (Booked / Refused: <categories>) of the other PR #51/#55 travel tasks, so a merge is simpler |
| Task prompt | Natural (case 001's home-visit request) | Still natural. Case 007: "Renee Castillo (Denver assignment, {{-100d}} through {{+150d}}) wants to fly home to Tulsa ... She's divorced and lives on her own, and she kept her condo in Tulsa", facts in a coordinator's own words, no field list. Case 006's "which is 400 miles even by road" is slightly leading |
| Skills | SKILL.md restated nine refusal rules and the fare rule | SKILL.md now only points to `policy.txt` (Chevron's real TDA handbook, 961 lines), describes the fare search and defines the answer line; the agent must find the rules in the handbook (home visits at policy.txt:684-708). Departs from the write-task "skill states every rule" item, with the PR's stated approval |
| Verifier | Solver in rules.py computes the answer from the case's fare_search.csv and the prompt facts; facts typed by hand per verifier | Same shape: `rules.solve` from fare_search.csv plus a hand-entered `visit(...)` per verifier (e.g. verifier_006.py:5). Each rule in rules.py cites the handbook (91-365 days, duplicate housing, accompanied none, 400 mi, 4/2 weeks, 14-day, round-trip/economy/non-refundable at policy.txt:705); none goes beyond policy.txt + SKILL.md |
| Use cases | 001-005 | 001-010. Answers on 2026-12-16: Booked 001, 003, 006; Refused 002 ADVANCE_PURCHASE, 004/008/010 ELIGIBILITY (assignment >365 d, accompanied with kept house, no duplicate housing: three different causes), 005 NO_COMPLIANT_FLIGHT, 007 FREQUENCY (single, 20 d), 009 ADVANCE_PURCHASE+APPROVAL. Data is realistic (real routes and carriers). Weak: 006 repeats 001/003's pattern (cheapest option is two one-ways, book the next round trip); no case is refused for DISTANCE (006 sits at exactly 400, which passes) |
| Difficulty | TBA | PR's Codex pilot 9/10 right, 5.3 mean tool calls: easy to medium; the work is reading the handbook and filtering fares |

- Open points from the staff review:
  - Facts typed by hand in each verifier: still open by design (verifiers/verifier_001.py-010.py, one `visit(...)` line each); they match the prompts as checked for 001-010.
  - 14-day edge relying on the run date: fixed in effect; all dates are relative placeholders and no case sits on day 14 (002 is +13d, 009 +9d, booked cases +16d or later). `./run.sh check task=energy-corporate-flight-booking` only fails on the expected "exactly 001-005" line.
  - Merge into alaska-aam60-flight-policy: not done; the task is still separate.
- New problems: none blocking. Minor: no DISTANCE refusal among the 10 cases; 006's "even by road" wording hints at the 400-mile edge.
- **Suggested decision: mergeable** — Same job as the other flight-policy tasks; the rewrite uses the real handbook and a code-computed answer, and the 10 cases cover distinct rules, so the original decision stands.
