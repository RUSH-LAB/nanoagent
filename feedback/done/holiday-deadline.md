# [ ] holiday-deadline

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: scheduling, business deadlines

Difficulty: Medium
  - Reason: The agent has to look up the holidays online and pick only those that apply: public holidays (not bank-only ones) that are nationwide or in the city's region, which it must work out from the city (Munich is in Bavaria), across New Year when the count runs into the next year

Skill summary: Someone has a deadline counted in business days ("reply within 3 business days", "delivery within 5 working days") and asks which day it falls on; it looks up that country's public holidays online, including those of the city's region, and counts forward skipping weekends and holidays; for example, a notice received in the US on Wednesday 27 November 2024 with 3 business days to reply runs out on Tuesday 3 December, because Thanksgiving (28 November) and the weekend are skipped, and a Munich delivery promised within 5 business days of 2 January 2025 skips 6 January, a holiday in Bavaria only

Background (non-technical general description): Contracts, legal notices and delivery promises are often counted in business days, which skip weekends and public holidays. Public holidays differ by country and often by region within a country. Nager.Date is a free public service that lists public holidays by country, and legal, finance and operations staff use such lists to compute deadlines

## [ ] Task prompt

- Example: We got a cure notice from a customer on November 27, 2024 giving us 3 business days to respond. Our reply went out on December 3. Was that the last day we had, or were we late? We're in the US.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who counts business days in a country or region can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any business day deadline in any country the API covers
- Reasonable: Yes
  - Reason: Contracts, notices and deliveries often run on business days and the regional holidays are easy to miss
- Why this specific skill: It names a free public holiday list (Nager.Date) and fixes which of its holidays count (public ones, nationwide or in the region) and how to count (from the day after the start), so every answer uses the same holidays
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the deadline and the skipped holidays the prompt asks for. The expected answer is computed by verifiers/days.py and deadlines.py from a saved copy of the API's data (holidays.json), with country, region, start and days pasted from each prompt. The two answer lines are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the date and the holiday list exactly, so a deadline that forgets one holiday is rejected
- Corner cases: Case 004 (Altdorf, canton of Uri): Nager.Date lists Epiphany (6 January) in Uri as an "Observance", not a public holiday, so the key does not skip it and the deadline is 7 January 2025; Epiphany is commonly given as a public holiday in Uri, so if that is right, the real deadline is 8 January and the case follows a mistake in the data source. The key uses a saved copy of the holidays, so if the live API changes a holiday the agent's right answer would be rejected. The first prompt asks whether a reply on December 3 was late, but the check compares the deadline line, so an agent answering only yes or no inside the block would fail

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #53 (Easy-Bob, zs56): Tasks: use cases 006-010 for four tasks and the new transit-fare-check task (zs56)
- Merged: yes
- What changed: added use cases 006-010 (deadlines in Montreal, Quebec; Victoria, Australia; Wellington, New Zealand; France; Houston, Texas; verifier_006.py-010.py). verifiers/holidays.json gains CA, AU, NZ and FR public holidays for 2025-2026 from Nager.Date (entries added only, none changed). Skill, cases 001-005 and days.py/deadlines.py unchanged.
- Review points it touches:
  - Verifier: the saved holiday data now covers four more countries; the new cases rely on regional holidays (Quebec, Victoria, Wellington, Texas).
  - Difficulty (medium): PR's Codex pilot 10/10 right, 3.4 mean tool calls.
- Your update:
