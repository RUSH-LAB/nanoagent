# [ ] vt-airfare-policy-booking

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight booking

Difficulty: TBA
  - Reason: TBA

Skill summary: It picks the one outbound flight a Virginia Tech traveller may book under the university's air travel policy, and says what the university will reimburse and which documents the booking needs

Background (non-technical general description): Virginia Tech is a large public university in Virginia, USA, and like most universities it has written rules for how staff and students may book and be reimbursed for work travel. Its air travel procedure covers matters such as which cabin is allowed, which airlines to prefer and what documents a booking needs. A university travel desk would apply it when booking a traveller's flight. The rules are summarized in the skill
## [ ] Task prompt

- Example: Jordan Patel (Mechanical Engineering, Blacksburg) is meeting our Toyota research partners at their Haneda office at 6:55 pm Tokyo time on {{+72d>work|%B %-d}}, the evening they land, so they'd leave {{+72d>work-1d|%B %o}}. Department funds, nothing federal, one checked bag, no personal days. Jordan asked for business: "It's a 14-hour flight and I go straight into the meeting. The Chicago connection has the better business fare if you can make it work." The booking tool's results are attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows Virginia Tech's own air travel procedure (20335e) and the booking tool's export
    - Why bundle: Any travel desk at the university can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any Virginia Tech flight booking, not just this traveller
- Reasonable: Yes
  - Reason: A travel desk has to book within the policy and say what is reimbursable and which documents are needed
- Why this specific skill: The cabin, airport and Fly America rules are the university's own
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the procedure: it is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision, option, reimbursable amount, documents and items not reimbursed. The expected answer is computed by oracle() in rules.py over the case's CSV, with the request's facts pasted per case and the dates counted from the run day (vtbook.py:decide), and the lines are the ones in the skill's Output format
- Too vague, what it would miss: Not too vague; a wrong option, amount or document list is rejected
- Corner cases: The lists are compared as sets and the amount without commas (vtbook.py:fields), so "$1,042.20" and a different order of documents are accepted though the skill shows neither; ties among itineraries are broken on the id as text (rules.py:ranking), which is fine for the three digit ids in the data

Feedback from human on verifiers:

TBA
