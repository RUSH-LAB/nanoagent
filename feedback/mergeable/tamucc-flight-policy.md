# [ ] tamucc-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides whether a Texas A&M University-Corpus Christi traveller's one-way flight should be booked now, held for later, or not booked at all under the university's travel guidebook, based on the trip request and the flight search results

Background (non-technical general description): Texas A&M University-Corpus Christi is a public university in Texas, whose employees must follow its travel guidebook and the state's travel rules when booking flights. Travel coordinators and travellers use Concur, a corporate travel booking tool, to search fares. The rules are summarized in the skill
## [ ] Task prompt

- Example: Dr. Felix Romero (Professor of Geospatial Computing) needs Houston to Denver on {{+2d>work-1d|%B %o}}. He defends the lab's grant renewal before a review panel at 9 the next morning, so he has to land by 8. It's on state funds. His words: "Economy please, but if no economy seat is left, book whatever the policy allows. I can't miss it." I exported the Concur search, it's attached. What do I book?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only applies to Texas A&M University-Corpus Christi and its Travel Guidebook, and it reads the Concur search export format
    - Why bundle: Anyone booking university travel at TAMU-CC can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any TAMU-CC flight booking question and any Concur search export
- Reasonable: Yes
  - Reason: Travel coordinators have to decide book, hold or refuse under the guidebook for every trip
- Why this specific skill: Because the guidebook rules (state contract airline, Austin approval, Fly America, local funds business class) are specific to this university
- Could other common skills do it: No
  - Reason: The guidebook is not attached and the run has no internet access, so the rules exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offers the prompt asks for. The expected answer is computed by the solver in rules.py (booking.py:expected) from the case's search export, but the trip facts (funds, approvals, arrive-by time) are typed into each verifier_00N.py by hand from the prompt. The Decision and Offer lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; the decision line and the set of Offer lines must match exactly (booking.py:check_answer), so a wrong fare or a missing second fare is rejected. It does not read the explanation
- Corner cases: Where the contract fare is not the lowest economy fare the solver expects both (rules.py:310), so an answer naming only the contract fare is rejected although the skill says the lower fare can be read as allowed. The first line is matched exactly, so Decision: Book is rejected. Offer order is free and a repeated Offer line is rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #55 (tejassaboo, tss10): Five Travel Policy Tasks (Tejas Saboo)
- Merged: yes
- What changed: SKILL.md rewritten to say only: follow the handbook in policy.txt beside it (added: the organization's real handbook, verbatim), what the search-results file holds, and the answer: one line, Booked: <option id> or Refused: <every reason that applies> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT), the same format as PR #51. The hold outcome is gone. The PR states this departs from the checklist item that the skill states every rule that decides the answer, with Prof. Anshumali's approval, so that a harness can pass the handbook in full or compressed. verifiers/rules.py and booking.py rewritten; contract.py and world.py removed. Cases 001-005 revised, 006-010 added.
- Review points it touches:
  - Decision (mergeable into alaska-aam60-flight-policy): not merged; now shares alaska's answer format and structure.
  - Skills: rules now only in policy.txt (TAMU-CC Travel Guidebook 2022, 7,731 words).
  - Verifier: new solver; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 9/10 right, 13.7 mean tool calls; the miss (005) refused with DESTINATION where ELIGIBILITY is expected.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into alaska-aam60-flight-policy (same job, another organization's rules) | Still holds, more so: the task now has alaska's exact structure (skill points to a verbatim `policy.txt`, same `Booked:`/`Refused:` answer and 8 labels, same solver layout). |
| Task prompt | Natural (001: Dr. Felix Romero, Houston to Denver) | Natural. New case 006: "Quick one before my next session. I'll be in El Paso that week for the regional higher-ed meeting, and from there I need to get to Austin …": a traveller's own note, signed "Renata". Some prompts hint at the rule tested (006 "Does Austin need anything else from me", 008 "Do I need to wait for an okay from the President"), natural for the persona. |
| Skills | Custom summary of the guidebook rules (contract airline, Austin approval, Fly America, local-funds business class) | SKILL.md states no rule: follow `policy.txt` (TAMU-CC Travel Guidebook rev. 2/23/2022, verbatim, 853 lines, 7,731 words); it describes the CSV, the cheapest-compliant tie rule, and the answer format. Departs from the checklist's "skill states every deciding rule", per the PR with Prof. Anshumali's approval. |
| Verifier | Code: solver on the case's export, trip facts typed by hand; Decision + set of Offer lines compared exactly | Still code: `rules.solve` on the case's own `search_results.csv` with the request's facts typed in each verifier (e.g. verifier_006.py:5); each rule is cited to policy.txt lines (rules.py:1-34). Open readings (STMP exception, "available" economy, fewest connections) are all enumerated and the solver raises if they disagree (rules.py:183-191), so no case turns on them. Rules come from policy.txt, not SKILL.md, by design. |
| Use cases | 001-005 | 001-010, mostly different rules: 006 Austin on gift (local) funds, no President's approval needed (→ PX4N-9TRE); 007 federal grant to Panama, U.S. code-share on Copa's nonstop (→ 5GWC-R8VD); 008 D.C. trip, notice given is not an approval (→ 2DNR-VX6M); 009 candidate's spouse on state funds, no department-head approval (→ Refused: ELIGIBILITY, APPROVAL); 010 contract airline has no timely seat (→ V2YB-6HJE). No template; realistic routes and fares. Weakest: 007 tests the same Fly America/no-Open-Skies rule as 003, differing only by the code-share designator; 006 is the local-funds mirror of 002. |
| Difficulty | TBA | Probably medium: PR's Codex pilot 9/10 (13.7 mean tool calls), the miss on 005 (DESTINATION instead of ELIGIBILITY); the agent must find the rules in a 7,731-word guidebook. |

- Open points from the staff review:
  - Trip facts typed by hand into each verifier: still so (verifier_00N.py `TRIP = trip(...)`), now with line-cited rules; acceptable, same as alaska.
  - Contract fare not the lowest economy fare, solver expected both: fixed in form; that reading is now one of the enumerated readings and the solver raises if it changes the answer (rules.py:206-214, 189-190), so every case has one right option.
  - First line matched exactly (`Decision: Book` rejected): the Decision line is gone; `Booked`/`Refused` is still compared case-sensitively (booking.py:76, 80), so `booked: X` fails. Minor, the skill gives the exact form.
  - Repeated Offer line rejected / offer order free: no longer applies, one option id; refusal labels are a set in any order, duplicates rejected (booking.py:77).
- New problems: none found. `./run.sh check task=tamucc-flight-policy` fails only on the expected "exactly 001.json ... 005.json" line; with the run date 2026-12-16 the solver gives one answer per case without error: 001 ZS83-T6CH, 002 Refused DESTINATION, 003 Q4CH-VFXU, 004 SEGA-K8YD, 005 Refused ELIGIBILITY, 006-010 as above.
- **Suggested decision: mergeable** — The task is sound (code-computed answers from real guidebook text, natural prompts), but it is still the same job as alaska-aam60-flight-policy with another organization's policy, and the PR made the two structurally identical.
