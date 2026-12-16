# [ ] fsd-africa-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight arrangement

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides which flight to buy for an FSD Africa traveller under the organisation's travel and expense policy, or whether the request should be held for approval or refused

Background (non-technical general description): FSD Africa is a development organisation that works to strengthen financial markets across Africa. Like most organisations that pay for staff travel, it has a Travel & Expense Policy that limits which flights and cabins can be bought and who must approve exceptions. A travel desk or booking agent would apply that policy to decide what to book, hold or refuse. The rules are summarized in the skill
## [ ] Task prompt

- Example: Hi, can you book Wanjiru's flight to London? She's meeting the FCDO team on Tuesday 19 January at 2pm and wants to fly out of Nairobi the night before. It's a long flight so she's asked for business class, but if she isn't entitled to it then economy is fine. She's a programme manager, JG5. The search results from the booking tool are attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows FSD Africa's own Travel and Expense Policy and its booking tool's export
    - Why bundle: Anyone at FSD Africa who books travel can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any FSD Africa flight booking question, not just these five travellers
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: The class table, the lowest cost direct flight rule and the flexible fare approvals are FSD Africa's own
- Could other common skills do it: No
  - Reason: The policy is not attached and the run has no internet access, so only the skill holds the rules

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the decision and the offer the prompt asks for. The expected answer comes from a solver in verifiers/ (rules.py solve) run on the case's search_results.csv with the traveller facts written in each verifier from the prompt. Any equally cheap offer is accepted, and a hold accepts either reading's fare. The Decision and Offer lines are in the skill's Output format
- Too vague, what it would miss: Not too vague for BOOK and REFUSE, since the offer must be one of the cheapest allowed ones. For a HOLD on a director it accepts both the business and the economy fare by design
- Corner cases: The verifier accepts an offer that lands exactly at the start time (rules.py in_time uses <=) while the skill says land before the traveller is due. Whether the cheapest offers tie on fare is handled, since all tied offers are accepted

Feedback from human on verifiers:

TBA
