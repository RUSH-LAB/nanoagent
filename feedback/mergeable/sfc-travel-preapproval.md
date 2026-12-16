# [ ] sfc-travel-preapproval

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (apply an organization's air travel rules to a trip), here checking a booking already made for the pre-approvals it needed and the reimbursable bags under another organization's policy. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, air travel policy

Difficulty: TBA
  - Reason: TBA

Skill summary: It checks an air booking a traveler has already made against the organization's air travel policy, lists every written pre-approval it needs, and says how many checked bags are reimbursable

Background (non-technical general description): Organizations that reimburse staff travel typically have an air travel policy that lets people book some flights freely but requires written approval in advance for others, for example for premium cabins, certain routes or extra baggage. The people who do this job are travel desk staff or finance reviewers who check a completed booking against the policy. The rules are summarized in the skill
## [ ] Task prompt

- Example: Quick check before I file this one. Wren Takahashi, our documentation lead in the Boston office, booked the 7:05 United through O'Hare this morning, UA 2411 and then UA 1938, in economy, for the Larkspur docs sprint in Portland. One checked bag. Wren added: "I took the 7:05 via Chicago so I'm in Portland before the kickoff dinner. And yes, Delta has a $410 fare, but it stops in Denver and again in Salt Lake City, and I'm not spending the whole day in airports." I've attached what the booking tool showed for that day. Does it need any written pre-approval?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows one organization's own air travel policy, with its dollar limits, advance purchase days and low-fare band
    - Why bundle: Anyone who audits travel bookings in that organization can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any one-way booking audit under this policy, not just this prompt
- Reasonable: Yes
  - Reason: Checking a booked flight against the policy before filing it is a real need
- Why this specific skill: The limits and the lowest logical fare rule are the organization's own and are only in the skill
- Could other common skills do it: No
  - Reason: Without the skill the agent does not know the limits, the 14 and 365 day rules or the $200 band, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the pre-approvals and the bag count the prompt asks for. The expected answer is computed in verifiers/booking.py by rules.preauthorizations from the case's search_results.csv and the booking facts pasted in each verifier file. The names, their order and the bag line are all in the skill's Output format
- Too vague, what it would miss: Not too vague; the whole answer is compared line by line, so a missing or extra pre-approval or a wrong bag count fails
- Corner cases: None found; the case files sit on the limits (a $520.01 fare is $200.01 over the lowest) and the code uses exact cents, so rounding is safe. booking.py skips rows not marked Available but the skill does not say so, though every row in these files is Available

Feedback from human on verifiers:

TBA
