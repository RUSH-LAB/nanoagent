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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into alaska-aam60-flight-policy (same job, another organization's rules) | Still holds, more so: the skill, answer format (`Booked:`/`Refused:` with the same 8 labels) and verifier layout are now the same as alaska's; only policy.txt and the cases differ. |
| Task prompt | Natural (001: Kevin Duarte, O'Hare to LAX) | Natural. New case 006: "This one's a little unusual, sorry. I'm starting a three-week on-site implementation at a customer in Denver and fly out of Charleston on …": an employee's own message about their spouse's ticket. 004 now says the VP "signed off on the trip and on business class" and asks "Which one do I book"; old 005 (double booking) replaced by a Mexico City trip with a State Department warning. |
| Skills | Custom summary of Blackbaud's rules | SKILL.md states no rule: it says to follow `policy.txt` (Blackbaud Travel Policy 2014, 9,397 words, verbatim), describes the CSV, the tie and "book what the traveller asks if allowed" rules, and the one-line answer. Departs from the checklist's "skill states every deciding rule", per the PR with Prof. Anshumali's approval. |
| Verifier | Code: rules.py solver on the CSV and the trip typed in each verifier | Still code: `rules.solve` on the case's own `search_results.csv` with the request's facts typed in each verifier (e.g. verifier_008.py:5); each rule cited to policy.txt lines (rules.py:1-35). Open readings (8-hour count, connection rule, upgradeable fares, <7 days, short drive) make the solver raise (rules.py:111-117, 145, 168, 172), so no case turns on them. Rules the agent applies come from policy.txt, not SKILL.md, by design. |
| Use cases | 001-005 | 001-010, each a different rule, no template, realistic routes and fares: 006 spouse for convenience with SVP advance approval → cheapest available (7QKD-M2RA); 007 vacation leg on Concur/corporate card → Refused: ELIGIBILITY; 008 international over 8 h only with segments combined + VP approval → cheapest available business (M5JW-8YAG); 009 domestic medical exception approved by travel dept and VP → business (V9TM-6CJA); 010 asks for upgradeable fare → cheapest economy (5WRN-KC8D). 008 is the other side of 004's rule and 009 of 003's, but each turns on a different clause. |
| Difficulty | Hard | Probably medium: PR's Codex pilot got 10/10 (7.3 mean tool calls). Only one of 10 cases is a refusal (007); the rest are "pick the cheapest compliant option". |

- Open points from the staff review:
  - Unclear 8-hour rule: fixed for scoring; the solver reads it every way and raises if the readings disagree (rules.py:139-146, 166-168), and 004/008 sit on the same side under all readings.
  - Dates rendered from the run's day, so a run crossing midnight could be judged against other dates: still open, unchanged (booking.py:32 renders with `rundate.today`).
  - Extra lines after the answer rejected: still so (booking.py:69, exactly one line inside `<answer>`); the skill says the answer is one line. `Booked` is compared case-sensitively (booking.py:77). Minor.
- New problems:
  - Cases 005 and 009 spell out the deciding facts and the doubt ("it isn't on the prohibited list … Someone on my team says trips like this need the CEO to sign off"; "The Travel Desk approved it, and so did his VP"), which points the agent at the clause tested. Natural for the persona; makes them easier.
  - 010's trap is weak: the cheapest fare (5WRN-KC8D, Southwest $214) is below even United's non-upgradeable fare, so an agent that only takes the cheapest economy fare gets it right without reading the upgradeable-fare or frequent-flier clauses.
  - `./run.sh check task=blackbaud-flight-policy` fails only on the expected "exactly 001.json ... 005.json" line. With the run date set to 2026-12-16 the solver gives one answer per case, no error: 001 P467-L4U5, 002 468H-6M9X, 003 SQDN-C4HQ, 004 FNDW-3N4Y, 005 X8RN-3VGA, 006-010 as above.
- **Suggested decision: mergeable** — The cases are sound and computed by code from their files, but the task is still the same job as alaska-aam60-flight-policy, now with an identical skill shape and answer format, so the staff's merge decision holds.
