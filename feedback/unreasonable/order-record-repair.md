# [ ] order-record-repair

**Decision: Drop. The repair rules are the made-up shop's own choices (which country names count, month-first dates, exactly five-digit order numbers, XML or free text blanked even when the value is visible), so it tests following invented rules; once written down it is a general parse-and-reformat coding exercise, and migrating a shop's order data is a developer's job, not an everyday need**

Author: Howard Lin (howardlinn)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, order records

Skill summary: It cleans up messy saved order records into the shop's import format by fixing each field with fixed rules and leaving blank any field it cannot repair with certainty

Background (non-technical general description): Online shops often have order data stored in messy, inconsistent forms, and they need to clean it before loading it into a new system. The task imagines a shop's data team preparing saved order records for import, where a wrong guess is worse than a blank that someone can look up later

## [ ] Task prompt

- Example: We're moving our order history from the old shop into the new system, and the support team saved these orders as text files over the years, in whatever shape they came in (they're in the orders folder). Can you clean them up into the import format? Leave anything you can't repair blank so we know what to chase.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the shop's own import format and its fixed repair rules for each field
    - Why bundle: Anyone moving old order records can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any folder of saved order files
- Reasonable: No
  - Reason: The rules are the made-up shop's own, and migrating order data is a developer's job
- Why this specific skill: The field rules, the country list and the leave blank rule are given only in the skill
- Could other common skills do it: No
  - Reason: Other common skills would not know the exact rules, such as which country names are accepted or that a blank is better than a guess

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the import file the prompt asks for. The expected lines are computed by repair() in verifiers/repair.py from the case's order files, and the header and columns are in the skill's Output format. But the order_id rule differs from the skill: the skill allows separators without ORD, the verifier only allows them after ORD
- Too vague, what it would miss: Not too vague; it compares every line of the file exactly, so a wrong or guessed field fails
- Corner cases: A bare #10231 or -10231 is repaired by the skill's order_id rule but the verifier expects it blank (normalize in repair.py); no case file has one. Quotes in a name: value record such as order_id: "ORD10302" are kept, so that field is blank

Feedback from human on verifiers:

TBA
