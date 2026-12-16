# [ ] ipa-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides which flight to buy for an IPA traveller under the organisation's global travel manual, or whether the request should be held for approval or refused

Background (non-technical general description): Innovations for Poverty Action (IPA) is a research and policy nonprofit that tests programmes meant to reduce poverty, with offices in many countries. Its Global Travel Manual sets rules on which flights and cabins staff may be booked on and when approvals are needed. A travel desk or booking agent would apply them. The rules are summarized in the skill
## [ ] Task prompt

- Example: Faith from our Kenya office needs to fly Nairobi to Johannesburg on {{+37d>work-1d|%-d %B}} for the partner workshop that starts the next morning at 9. Samuel (her supervisor) signed her travel request yesterday. The Country Director is travelling and hasn't looked at it yet. Search results attached, what should I do?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the IPA Global Travel Manual and the booking tool's export format
    - Why bundle: Anyone at IPA who books flights can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any IPA flight booking question
- Reasonable: Yes
  - Reason: A travel coordinator needs to decide which fare to buy, hold or refuse under the manual
- Why this specific skill: The manual's approval, fare, upgrade and Fly America rules, including the unclear most direct and expeditious wording, are only in the skill
- Could other common skills do it: No
  - Reason: The manual is not attached and the run has no internet access, so no common skill knows IPA's rules

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offer the prompt asks for. The expected answer is computed from the case's search_results.csv by the solver in verifiers/rules.py, with the trip facts pasted from each prompt and the dates moved with the run day. When the rules allow several offers, any one is accepted as the skill says. The Decision and Offer lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; the decision must match exactly and the offer must be one of the allowed ones, so a dearer fare or an unapproved booking is rejected
- Corner cases: A reply that names two offers is rejected even if one is right, while the skill asks for one. The solver raises an error for an arrival within three hours of the work start (rules.py:191), which the skill does not mention, so those cases are avoided by design

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #55 (tejassaboo, tss10): Five Travel Policy Tasks (Tejas Saboo)
- Merged: yes
- What changed: SKILL.md rewritten to say only: follow the handbook in policy.txt beside it (added: the organization's real handbook, verbatim), what the search-results file holds, and the answer: one line, Booked: <option id> or Refused: <every reason that applies> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT), the same format as PR #51. The hold outcome is gone. The PR states this departs from the checklist item that the skill states every rule that decides the answer, with Prof. Anshumali's approval, so that a harness can pass the handbook in full or compressed. verifiers/rules.py and booking.py rewritten; contract.py and world.py removed. Cases 001-005 revised, 006-010 added; 010's prompt no longer says "before it's booked".
- Review points it touches:
  - Decision (mergeable into alaska-aam60-flight-policy): not merged; now shares alaska's answer format and structure.
  - Skills: rules now only in policy.txt (IPA Global Travel Manual 2021, 10,801 words).
  - Verifier: new solver; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 9/10 right, 15.5 mean tool calls; the miss (005) bought the refundable fare the traveller asked for.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into alaska-aam60-flight-policy (same job, another organization's rules) | Still holds, more so: the task now has alaska's exact skill shape (handbook in `policy.txt`) and answer format (`Booked:`/`Refused:` with the same 8 labels), so it differs only by the handbook. |
| Task prompt | Natural (Faith, Nairobi to Johannesburg) | Natural. New case 006: "I'm on the Global Team here in New York and need to get to Manila for the enumerator training at our Philippines office…": a traveller's own note asking for a night in Seoul. 008 and 009 end by asking the tested question ("I honestly don't know if we're supposed to wait for him too?", "My instinct is United because it's federal money, is that right?"), which points the agent at the rule. |
| Skills | Custom summary of the manual's approval, fare, upgrade and Fly America rules | SKILL.md states no rule: it says to follow `policy.txt` (IPA Global Travel Manual, Oct 2021, verbatim, 10,801 words), describes the CSV, and gives the one-line answer. Departs from the checklist's "skill states every deciding rule", per the PR with Prof. Anshumali's approval. |
| Verifier | Code: solver in rules.py on the case's CSV; any allowed offer accepted | Still code: `rules.solve` on the case's own `search_results.csv`, with the request's facts typed in each verifier (e.g. verifier_007.py:5-6). Each rule cites policy.txt lines (rules.py:1-49); open readings (most direct route, spare time before the business, free-change fares, note age, rest-stop flight time) are all computed and the solver raises if they disagree (rules.py:294-304), so no case turns on them. |
| Use cases | 001-005 | 001-010. New: 006 rest stop allowed only with layover ≤24 h (cheapest option lays over >24 h → UTWJ-DLX8), 007 CFO okay conditional on a 430-day-old note, Basic Economy not changeable and Economy Plus an upgrade (→ QK9L-BXJ3), 008 hosting director's approval not required, cheapest lands too late (→ RJQZ-N7H6), 009 NSF-funded, Air France allowed under US-EU Open Skies (→ MVR3-K7PD), 010 sponsor's written approval missing (→ Refused: APPROVAL). Realistic routes and fares, no template. Weak: 007 overlaps 004 (premium economy refused, cheapest economy bought); 010 repeats 001's answer and "fares are rising, book now" framing, and its prompt states the sponsor requirement itself. |
| Difficulty | TBA | Probably medium: the PR's Codex pilot got 9/10 (15.5 mean tool calls); the agent must find the rules in a 10,801-word manual, and 006/007 carry several traps each. |

- Open points from the staff review:
  - Mergeable into alaska-aam60-flight-policy: still open, the PR did not merge them; both tasks now share skill structure and answer format (compare the two SKILL.md files).
  - A reply naming two offers is rejected: still so, the answer must be one line with one id (booking.py:70-86); the skill asks for exactly that.
  - Solver raises on an arrival within three hours, not in the skill: replaced; the solver now tries landing before the start and with 2 h to spare (rules.py:79, 299) and raises only if they give different answers, so cases are still built to avoid the open reading, which is the intended design.
  - Unclear "most direct and expeditious" wording: handled by computing three readings (rules.py:288-291) and requiring them to agree.
- New problems:
  - 010's flight file has SAL (San Salvador), which is not in `AIRPORTS` (rules.py:64-71); harmless now because the trip is refused before any flight is checked, but it would raise a KeyError if the case changed to a booking with a Fly America check.
  - `./run.sh check task=ipa-flight-policy` fails only on the expected "exactly 001.json ... 005.json" line. With the run date 2026-12-16 the solver gives one answer per case, no error: 001 Refused APPROVAL, 002 B3EJ-4295, 003 R9NF-GY2Y, 004 HZP6-7YPZ, 005 S843-ECMB, 006-010 as above.
- **Suggested decision: mergeable** — The new cases are sound and code-checked, but the task is still the same job as alaska-aam60-flight-policy with another organization's handbook, now with an identical skill and answer format, so the staff decision stands.
