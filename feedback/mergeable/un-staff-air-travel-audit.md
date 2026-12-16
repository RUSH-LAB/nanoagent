# [ ] un-staff-air-travel-audit

**Decision: Mergeable into alaska-aam60-flight-policy, which is kept. Same job (apply an organization's real travel rules to a flight booking), here the United Nations' rules for official travel: the cabin a staff member is entitled to, checking the booking search rather than the traveller's claims, and every rule the trip breaks. The author gets credit**

Author: Tejas Saboo (tejassaboo)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: RAG, travel audit

Difficulty: TBA
  - Reason: TBA

Skill summary: It audits a proposed UN official trip by working out which cabin the traveller is entitled to, checking the booking search rather than the traveller's own claims, and listing every travel rule the trip breaks

Background (non-technical general description): The United Nations has an administrative rule on official travel that sets which class of air ticket staff and other officials may fly, depending on their category and how long the journey is. A certifying officer checks each proposed trip against it before or after tickets are bought. The rules are summarized in the skill.

## [ ] Task prompt

- Example: Can you check this one before I certify it? Mekdes Alemu, a P-4 statistician in ECA's Statistics Division here in Addis Ababa, is going to Geneva on official business to brief the Statistical Commission's bureau. She flies on {{+26d>work|%B %-d}}, put the request in on {{-4d>work|%B %-d}}, and the ticket goes out on {{+6d>work|%B %-d}}. She's proposed business on Turkish, TK 677 to Istanbul and TK 1917 on to Geneva, and wrote: "Addis to Istanbul is just under five hours, the connection is two hours and a minute, then four hours to Geneva. That adds up to eleven hours of travel, so I've proposed business." The booking tool's options for that day are attached.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the UN's travel rules (ST/AI/2013/3/Rev.1) as the organization reads them, with its own clarifications, and assumes the booking tool's export format
    - Why bundle: Any certifying officer in the organization can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any UN official trip audit, not just this traveller
- Reasonable: Yes
  - Reason: A certifying officer has to check a trip against the rules before certifying it
- Why this specific skill: The entitlement and route rules are the organization's own, with its own wording for edge cases
- Could other common skills do it: No
  - Reason: The rules and their clarifications exist only in the skill, and the run has no internet access

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the entitled cabin, every violation and the compliance line. The expected lines come from oracle() in rules.py run over the case's search_results.csv, with the request's facts pasted per case and the dates counted from the run day (audit.py:expected). Every line it enforces is in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares each line exactly, so a wrong cabin, a missing or extra violation or a wrong order is rejected
- Corner cases: None found; the 120-minute layover cap, the exactly 12 hour stopover, the 240 minute limit and the 16 and 21 day limits are all coded as the skill says (rules.py), and extra lines are rejected

Feedback from human on verifiers:

TBA
