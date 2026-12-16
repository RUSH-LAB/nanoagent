# [ ] marketing-flight-booking

**Decision (suggested by AI): mergeable into alaska-aam60-flight-policy, which is kept. Same job (book or refuse a work flight from the fare search under an employer's travel handbook), here Interpublic Group's policy, with the same skill layout, answer format and verifier layout as alaska's; it can be merged into one task with several policies later. The author gets credit**

Author: Swaha Roy (swaharoy)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: RAG, flight arrangement

Difficulty: Medium
  - Reason: The agent must find section 7 in an 8,849-word handbook and apply a few rules (no web or upgraded fares, the 2-hour window, the class of service rules with the 2-class front cabin, group travel limits, risk rating 5) to a short fare search; each case turns on one or two of them. The PR's Codex pilot got 9/10 right with 14.0 mean tool calls

Skill summary: It books the cheapest flight that Interpublic Group's travel policy allows for an employee's trip from the booking tool's fare search, or refuses it with the policy's reasons

Background (non-technical general description): Interpublic Group (IPG) is a large advertising and marketing holding company. Its US and Canada travel and entertainment policy (SP&P 113) says which fares, cabins and flights employees may book, how many employees may fly together and which destinations need the crisis management VP's approval. Travel arrangers apply it when booking. The handbook is attached to the skill verbatim; the skill states no rule itself.

## [ ] Task prompt

- Example: Can you get Leilani Park from Newark to Honolulu on January 7, leaving around 9 a.m., for the tourism board shoot? She'd like business for an 11-hour flight. Search attached.
  - Note: The date is filled in as a run on 16 December 2026 sees it; the use case writes it as a placeholder that moves with the run day
- Natural or too structured: Natural
  - Reason: Short arranger requests with a fare search attached. Some prompts hand over facts the agent could not look up (008 and 009 give the destination's risk rating, 010 the department sizes), which is natural for an arranger but names the input each rule needs

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It only works for IPG employees, who follow IPG's own travel policy
    - Why bundle: All IPG travel arrangers can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any IPG flight booking question
- Reasonable: Yes
  - Reason: The skill points to the company's real handbook (policy.txt), describes fare_search.csv, says to book the cheapest compliant option (any tied one, the asked cabin if allowed) and fixes a one-line answer: Booked: <id> or Refused: <reasons> from 8 labels. It states no rule itself, which the PR says departs from the checklist with Prof. Anshumali's approval. Five of the 8 labels (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL) never apply under IPG's policy; they are shared with the other flight tasks
- Why this specific skill: Because no general skill will know IPG's travel policy
- Could other common skills do it: No
  - Reason: The rules are only in policy.txt; the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: The expected answer is computed by rules.solve from the case's own fare_search.csv (rendered for the run date) and the request's facts typed into each verifier (e.g. verifier_006.py:5). rules.py:1-17 maps each rule to policy.txt 7.1, 7.3-7.5, 7.7, 7.9, 7.11, 7.13; the 2-class front cabin rule is policy.txt:299. Open readings (a departure exactly 2 hours off, whether a connection's flights add up past 6 hours) make the solver raise (rules.py:74, 96), so no case turns on them
- Too vague, what it would miss: Not too vague; one line, the booking must be one of the cheapest right options, a refusal's labels compared as a set (booking.py:67-83)
- Corner cases: "Booked"/"Refused" are compared case-sensitively (booking.py:77, 81). The solver reads 7.9's "should" and 7.11's "may not be permitted" as refusals; the CEO/CFO direct-reports clause of 7.9 is not encoded, and no case needs it. None other found

Feedback from human on verifiers:

## Updates from student PRs

### PR #51 (swaharoy, sr112): Five Travel Policy Tasks
- Merged: yes
- What changed: new task (skill book-ipg-flight with Interpublic Group's travel policy 7.1-7.13 as policy.txt: group travel limits, destination risk ratings, fare types, the departure window, class of service; 10 cases; verifiers/rules.py and booking.py). The skill no longer states the rules: SKILL.md says to follow the handbook in policy.txt beside it (the company's real handbook, verbatim), describes the fare search file and defines the answer: one line, Booked: <option id> or Refused: <categories> from a fixed list (ELIGIBILITY, FREQUENCY, DISTANCE, ADVANCE_PURCHASE, APPROVAL, GROUP_TRAVEL, DESTINATION, NO_COMPLIANT_FLIGHT); a refusal lists every category that applies, in any order; any option tied for cheapest is accepted. This departs from the write-task checklist item that the skill states every rule that decides the answer (the PR says so; PR #55 says the team has Prof. Anshumali's approval). The solver raises at a boundary the handbook leaves unsettled (such as exactly 2 hours), so no case sits on one.
- Review points it touches: every field is new (no earlier review).
  - Decision: same job as the alaska-aam60-flight-policy group (book or refuse a work flight under an employer's handbook).
  - Verifier: EXPECTED computed by rules.py from each case's fare_search.csv and prompt facts; check passes on 10 cases and 366 run dates.
  - Difficulty: PR's Codex pilot 9/10 right, 14.0 mean tool calls.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, realistic routes, carriers and fares, no template; with the run on 2026-12-16 the solver gives one answer per case and raises on none over 366 run dates: 001 cheapest outside web/upgraded fares and the window (-04), 002 12 of a 20-person division → Refused: GROUP_TRAVEL, 003 exactly half of a manager's reports, allowed (-02), 004 Mexico is coach though business is asked (-03), 005 business to London, cheapest business is a web fare (-03), 006 Hawaii on a 2-class plane, front cabin sold as First (-01), 007 3.5 h to Bogotá with a CFO class exception → business (-02), 008 Haiti rated 5, no Crisis Management approval → Refused: DESTINATION, 009 Lagos rated 4 does not stop it, cheapest is a web fare (-02), 010 21 employees over the cap of 20 → Refused: GROUP_TRAVEL. 001, 004 and 009 are all "cheapest economy, skip the web fare and the window" with one extra twist each; 002 and 010 refuse under different clauses of 7.9. Weakest: 009 (the rating 4 changes nothing) and 008 (one option only, the prompt says nobody asked Crisis Management).
- New problems: Several prompts point at the rule they test: 006 "business for an 11-hour flight", 007 "It's only about three and a half hours, but our agency CFO approved business", 008 "nobody's asked Crisis Management about it yet". Natural for an arranger, but it makes those cases easier. `./run.sh check task=marketing-flight-booking` stops only at the expected "exactly 001.json ... 005.json" line.
- **Suggested decision: mergeable** — Same job, skill layout, answer format and verifier as alaska-aam60-flight-policy and the other flight-policy tasks already marked mergeable into it; only the handbook and cases differ. Move from new to mergeable (into alaska-aam60-flight-policy).
