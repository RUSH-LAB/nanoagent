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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: the task is still natural requests over a real manual with a code-computed answer; only the answer format and the skill's form changed. |
| Task prompt | Natural (case 001: Vancouver salmon meetings, federal grant) | Natural. New case 006: "Hi, I need my flight home from Seattle booked. I'm finishing up the field audit down there, and the close-out meeting with the company's controller is …": a traveller's own email asking for a cheaper next-morning flight. 001 now adds "no Open Skies agreement covers this route", 003 moves the earlier trip home into the same month, 004 moves the missing approval to the deputy commissioner. |
| Skills | Custom summary of AAM 60 rules; the manual itself not attached | SKILL.md states no rule: it says to follow `policy.txt` (AAM 60, verbatim, 1,190 lines), describes the CSV and the answer `Booked: <id>` or `Refused: <reasons>` from 8 labels. Departs from the checklist's "skill states every deciding rule", per the PR with Prof. Anshumali's approval. |
| Verifier | Code: rules.solve on the case's CSV, Decision + Option compared exactly | Still code: `rules.solve` on the case's own `search_results.csv` with the request's facts typed in each verifier (e.g. verifier_006.py:5); each rule is cited to policy.txt lines (rules.py:1-35) and checked against them (309-321, 328-358, 853-855). Open readings make the solver raise, so no case turns on them. Rules the agent applies come from policy.txt, not SKILL.md, by design. |
| Use cases | 001-005 | 001-010, each a different rule: 006 extra night only if flights land after 10 p.m. (→ YU36-8JE8), 007 over 300 lb, first class cheaper than two coach seats (→ 99M6-JNNW), 008 Open Skies carrier beats U.S. flag fare (→ PZWG-Y3G4), 009 non-employee in-state, no Governor's Office needed (→ 9PEY-F2HK), 010 travel plan as approval + agency-required refundable (→ LGF5-RFJL). No template; realistic routes and fares. 008 shares Fly America with 001 but turns on the Open Skies exception, so it is different in substance. |
| Difficulty | Hard | Probably medium: PR's Codex pilot got 10/10 (12.6 mean tool calls); still needs the agent to find the rules in a 10,574-word manual. |

- Open points from the staff review:
  - No source for the rules (manual not attached): fixed, `skill/book-alaska-flight/policy.txt` holds the manual.
  - 001's 6 pm opening session read as an 18:00 arrive-by deadline: still open but unchanged and minor (verifier_001.py:5 `arrive_by="18:00"`; prompt "The opening session is at 6 that evening").
  - Case-sensitive comparison (`Decision: Book`): the Decision line is gone; the kind is still compared case-sensitively (`booking.py:80`, `kind.strip() != "Booked"`), so `booked: X` fails, while the id and refusal labels are stripped and refusal labels compared as a set in any order (booking.py:76-79). Minor, the skill gives the exact form.
  - A hold had to name the held fare: no longer applies, the hold outcome is gone.
  - Two readings of the routing rule: still both accepted (rules.py:228-232).
- New problems:
  - Case 010: the refundable requirement comes from the section chief ("Karen decided the ticket has to be refundable"), while policy.txt says "agencies should make this business decision"; the solver treats it as the agency's decision (verifier_010.py:5 `refundable_needed=True`). Defensible, but a careful agent could question it.
  - Case 009's prompt asks the two policy questions outright ("Is that a problem? And does it matter that he's not on the state payroll?"), which points the agent at the rules it tests. Natural for the persona; makes the case easier.
  - `./run.sh check` cannot run in this worktree (no `.venv`); with the main checkout's venv, `benchmark/check.py task=alaska-aam60-flight-policy` fails only on the expected "exactly 001.json ... 005.json" line. With the run date set to 2026-12-16 the solver gives one answer per case, no error: 001 BCHV-JTCZ, 002 QH3B-A5C8, 003 Refused FREQUENCY, 004 Refused APPROVAL, 005 MG9Q-8U5D, 006-010 as above.
- **Suggested decision: done** — Each new case tests its own manual rule, and each answer is computed by code from the case's files with line-cited rules. The skill now deliberately states no rules, which the PR says was approved.
