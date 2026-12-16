# [ ] uk-dbt-flight-policy

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (book, hold or refuse a work flight from the flight search under an organization's travel policy), with only another organization's rules; it can be merged into one task with several policies later. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, flight booking

Difficulty: TBA
  - Reason: TBA

Skill summary: It decides, for each supplier traveller on a UK government expo contract, whether their flight can be booked under the travel expenses policy, needs someone's sign-off first, or must be refused, using their request, any advance authorisation and the booking tool's search results

Background (non-technical general description): The UK Department for Business and Trade (DBT) is the British government department responsible for trade and business policy, and it runs large events such as its Expo 2025. Suppliers on such government contracts book their own staff travel and claim the cost back under the contract's travel and expenses policy, which sets limits on fares, cabins and approvals. The rules are summarized in the skill
## [ ] Task prompt

- Example: This week's flight requests are in. I've exported the request log and put all the searches from the booking tool in one file, both attached. What should I do with each one?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the UK DBT Expo 2025 contract's own travel policy (Schedule 31) and the request log and booking tool exports the supplier uses
    - Why bundle: Any supplier on the contract can use it, and it can work together with other booking skills
- Unique and specific to the task prompt: No
  - Reason: It works for any batch of traveller requests under this contract, not just this prompt
- Reasonable: Yes
  - Reason: A supplier has to check every ticket against the contract's policy to claim the cost back
- Why this specific skill: The booking rules come from one contract's policy, which no general skill will know
- Could other common skills do it: No
  - Reason: Without this skill the agent has no source for the rules: the policy is not attached and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one decision and offer code per traveller. The expected lines are computed by solve() in policy.py from the case's two CSV files, and only the request facts (cabin, whether the date can move, work-only date, train) are pasted per case in verifier_00N.py. decision.py:check_decisions enforces exactly the lines in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every traveller's line exactly, so a wrong decision or a wrong offer code is rejected
- Corner cases: None found; the comparison is exact and case-sensitive on the name and offer code, which the skill also fixes, and it needs one line per traveller in the order of the log

Feedback from human on verifiers:

TBA
