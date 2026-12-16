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
