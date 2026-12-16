# [ ] vc-data-normalizer

**Decision: Mergeable into vc-report-generator, which is being revised. Tracking YC startups is a real investor need, but this version is general data cleaning with the fund's own exchange rates on made-up companies; in the merged task reading funding rounds and batch codes is one step of the screening memo. The author gets credit**

Author: as620-rgb
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, startup funding

Difficulty: TBA
  - Reason: TBA

Skill summary: It cleans up a list of startups by turning their messily written last funding round into a dollar amount, round name and total, and their Y Combinator batch label into a season and year

Background (non-technical general description): Venture capital funds track startups in spreadsheets where funding rounds and accelerator batches are typed in many inconsistent ways. Y Combinator is a well-known US startup accelerator that admits companies in seasonal batches (winter and summer, and more recently other seasons). An analyst would clean this data into one consistent form so companies can be compared

## [ ] Task prompt

- Example: Our deal tracker is a mess: people pasted the last round however the source wrote it, in whatever currency, and the YC batch in every format going. The export is attached. Can you normalize each company's last round to US dollars with its round and batch, and give me the total disclosed and how many don't disclose?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It uses the fund's own fixed exchange rates and its own output format for rounds and batches
    - Why bundle: Any analyst who keeps a deal tracker can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any list of startups with messy round text and YC batches
- Reasonable: Yes
  - Reason: Part of a real investor need (tracking YC startups), merged into vc-report-generator
- Why this specific skill: The fund's rates are fixed and are not today's market rates, which no general skill will know
- Could other common skills do it: No
  - Reason: Other skills would use market rates and their own format, and the fund's rates exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every company's amount, round and batch, and the two totals. The expected lines are computed by rules.normalize from the case's CSV (or from the companies the prompt lists, pasted in verifier_002.py), and startups.py enforces the line format that the skill's Output format states
- Too vague, what it would miss: Not too vague; it compares every line, the total and the undisclosed count, so a wrong rate, rounding or batch is rejected
- Corner cases: Lines are compared ignoring case (startups.py:check_answer), so a company written in the wrong case or "series a" is accepted; otherwise none found, and thousands commas inside amounts are not touched by the spacing cleanup

Feedback from human on verifiers:

TBA
