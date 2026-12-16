# [ ] mortgage-payoff

Author: vedant-80
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, mortgage loans

Difficulty: Medium
  - Reason: The agent has to play out hundreds of months to the cent (interest rounded each month, a smaller last payment) rather than use a formula, and spot loans that never pay off, such as a payment that only covers the interest or one so close to it that payoff would take over 100 years

Skill summary: A homeowner asks how much sooner they would pay off their mortgage, and how much interest they would save, by paying a bit extra each month; it plays out the loan month by month, with and without the extra payment, and reports how many months each way takes, the total interest and the savings; for example, $200,000 at 5.5% paying $1,500 a month takes 207 months and $109,805.22 in interest, while adding $250 a month takes 163 months and saves $25,870.61, and a payment that only covers the interest never pays the loan off

Background (non-technical general description): A fixed-rate mortgage is a home loan repaid in equal monthly payments, where each month's interest is charged on the remaining balance. Homeowners often ask how much sooner they would finish, and how much interest they would save, by paying a bit of extra principal each month. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Mortgage question: I owe $200,000 at a fixed 5.5%, my P&I payment is $1,500 a month, and I'm thinking of adding $250 extra toward principal every month. How long until it's paid off and how much interest do I pay, versus just paying the $1,500?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a fixed rate mortgage can use it, and it can work together with other finance skills
- Unique and specific to the task prompt: No
  - Reason: It works for any balance, rate, payment and extra payment
- Reasonable: Yes
  - Reason: Homeowners often ask when a mortgage ends and how much an extra payment saves
- Why this specific skill: It fixes the rounding of monthly interest, the never pays off cases and the 1200 month limit
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the payoff months, interest and savings the prompt asks for. The expected lines come from a Decimal replay in verifiers/oracle.py of the loan figures typed into each verifier from its prompt. Every line it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares all six lines exactly, including never and n/a
- Corner cases: Case 005 ($500,000 at 7% paying $2,917, just 33 cents over the first month's interest) would take about 130 years, so the skill's 1200-month limit makes the baseline "never", which matches what a homeowner should hear. case 003 has a payment equal to the first month's interest so the baseline is never, which the skill covers with its not more than rule, and case 002 gives Months saved 0 and Interest saved $0.00, which follow from the skill's formula but are not shown in it

Feedback from human on verifiers:

TBA
