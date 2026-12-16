# [ ] av-linear-solver

Author: aidenvierra
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: calculation, linear equations

Difficulty: Medium
  - Reason: The agent has to turn a story into equations, some with hidden facts such as "twice as many students as seniors", then solve them exactly with fractions; it must also notice when the facts repeat each other and leave more than one answer, or contradict each other and leave none, which is easy to miss

Skill summary: It solves a set of linear equations: for example, from several receipts that show only the total, it works out the price of each item, or says when the receipts contradict each other or don't give enough information

Background (non-technical general description): Systems of linear equations, where several facts each add up unknown amounts, are a core part of school algebra and arise in everyday cases such as recovering item prices from receipt totals. Depending on the facts there may be exactly one answer, none because they contradict, or many because they do not pin everything down. Exact fractions are used so that results are not rounded

## [ ] Task prompt

- Example: Our office does a coffee run every morning and the café's receipts only show the total, which is a pain for expenses. Monday we got two lattes, a croissant and an orange juice for $15.75. Tuesday was one latte, two croissants and two juices for $18. Wednesday three lattes and a juice, $17. How much is each thing?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone with a few unknowns and linear facts can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any set of linear facts
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It makes the agent give exact values and tell apart one, none and many solutions, in a fixed format
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks one, none or many and the exact values. The solution is computed by exact Gauss-Jordan elimination with fractions (linear.py:15-34) from the equations the task author wrote for each prompt. The format follows the skill's Output format, except that value spelling is checked more loosely than the skill says
- Too vague, what it would miss: Not too vague on the numbers, but the name before the colon is never compared (linear.py:94), so right values under wrong labels in the right order are accepted
- Corner cases: Values are compared as fractions (linear.py:97), so 4.50 or 6/4 is accepted where the skill requires 4.5 or 3/2. The elimination assumes a square system, which holds in every case

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #63 (aidenvierra, ahv5): av- tasks: add use cases 006 to 010 to each of the five tasks
- Merged: yes
- What changed: cases 006-010 added, each computing EXPECTED with the shared solver (linear.py): 006 four cafe item prices from an attached CSV of Monday orders and card charges (team_coffee_orders_nov.csv); 007 fruit prices where the third total is the sum of the first two (many solutions); 008 ticket prices from three nights' takings that contradict each other (no solution); 009 a homework system whose exact answer has fractions; 010 three kitchen roles' hourly rates from an attached CSV of hours and wage bills (wages_summary_Q3.csv). SKILL.md, env/, cases 001-005 and the solver unchanged.
- Review points it touches: Task prompt: five more prompts, two with the facts in an attached spreadsheet rather than the message. Difficulty: the review's reason (repeated facts leave many answers, contradicting facts none) is now exercised by 007 and 008 too.
- Your update:
