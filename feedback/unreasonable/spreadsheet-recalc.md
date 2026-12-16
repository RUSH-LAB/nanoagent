# [ ] spreadsheet-recalc

**Decision: Drop. Not realistic: opening the file in Excel or Google Sheets shows every cell's value at once, so no one has a sheet worked out by hand; the evaluation rules are the author's own (exact fractions, its own error order), so the expected answer can differ from what a real spreadsheet app shows, and two of the five cases are developers testing a formula engine. A realistic version would have the agent operate a real spreadsheet app such as Excel, outside this benchmark**

Author: Fanjiang Ye (Dylan1229)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: simulation, spreadsheets

Skill summary: It works out the values of spreadsheet cells, including formulas, errors and circular references, from an exported copy of the sheet under exact evaluation rules

Background (non-technical general description): Spreadsheets such as Excel or Google Sheets store formulas that reference other cells and compute values from them. Analysts and accountants often need to know what a sheet's cells would show when only the raw formulas are available, for example from a file export. The rules are summarized in the skill.

## [ ] Task prompt

- Example: quick sanity check on my monthly budget sheet, attached as a CSV export with the formulas in it. What do B5 through B9 come out to?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill defines its own evaluation rules (text in arithmetic gives #VALUE!, number < text < boolean, #CIRC! for any cycle even in an untaken IF branch) which differ from real spreadsheet apps
    - Why bundle: Anyone with a CSV export of a sheet can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any sheet export, not just these cells
- Reasonable: No
  - Reason: Not realistic: a spreadsheet app already shows every cell's value
- Why this specific skill: The exact rules for errors, comparison, rounding and cycles are stated only in the skill
- Could other common skills do it: No
  - Reason: A general spreadsheet skill would follow Excel or LibreOffice behavior, which differs from these rules in several places

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It asks for the right cells and computes the expected values by evaluating the case's CSV with a solver (recalc.py, formula.py), and the output format is in the skill. But the number comparison in sheet.py same() is loose
- Too vague, what it would miss: It accepts a number that rounds to the expected value at the expected's own decimals: for an expected whole number like 12 it accepts 12.4 (sheet.py same(), places taken from the expected). So some wrong answers are accepted
- Corner cases: Expected 12 and reported 12.4 passes, and expected 2.68 and reported 2.684 passes. Text is compared exactly, so a text answer with changed case or spaces inside is rejected after whitespace collapsing

Feedback from human on verifiers:

TBA
