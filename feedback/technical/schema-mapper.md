# [ ] schema-mapper

**Decision: Technical. Mapping a partner's or an old system's customer export onto the company's own customer fields before an import is real work, but it is a data team's import step, not an everyday need; the headers are often foreign or meaningless, so it takes reading the values as well, and the customer lists are generated so the answer key is known**

Author: Runhua Liu (XcutingUnicorn235)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: matching, customer data

Difficulty: Medium
  - Reason: Each column must be judged from its header and its values together: foreign or meaningless headers (attr19, champ_12), a full name next to separate first and last names, money columns that are spending rather than a credit limit, and columns that look like a field but belong to something else, such as a last-login date

Skill summary: Before loading a partner's or an old system's customer list into their own customer database, someone asks which of their fields each column goes to; it reads each column's header and values together, since headers are often abbreviated, in German, Spanish or French, or meaningless, and says which field the column fills or that it should not be imported; for example, a column headed "handy" (German for mobile phone) is the phone, "Contacto" holding email addresses is the email, and "batch_ref" or "COMPANY" is not imported

Background (non-technical general description): When a company takes in a customer list from a partner or an old system, the columns rarely match its own customer database, so someone has to decide which source column feeds which standard field (name, email, phone, address and so on) and which to leave out. This is routine data-import work for CRM, data and operations teams, and headers are often abbreviated, in other languages or meaningless, so the values themselves matter

## [ ] Task prompt

- Example: We're importing a French partner's customer list into our CRM. Can you tell me which of our fields each column in their export goes to?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill maps columns to one company's own customer record, with its 14 fields and its own rules for which columns are not imported
    - Why bundle: Anyone who imports customer lists into a CRM can use it, and it can work together with other data cleaning skills
- Unique and specific to the task prompt: No
  - Reason: It works for any messy customer export, not just the one in the prompt
- Reasonable: Yes
  - Reason: Mapping a partner's or an old system's columns before an import is real work, but it is a data team's step, not an everyday need
- Why this specific skill: The target fields and the rule that a header like last login or credit limit is not imported are only in the skill
- Could other common skills do it: No
  - Reason: Other skills do not know the company's field list, so they cannot say which columns to leave out or which field a vague header means

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the mapping the prompt asks for. The expected lines come from a seeded generator in verifiers/generator.py that plans each column's field, and mapping.py:expected refuses a case its careful_reading does not decide. The format (header, colon, field or unmapped, in the file's order) is stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every line to the expected "header: field" exactly, so one wrong column fails the case
- Corner cases: None found

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #60 (XcutingUnicorn235, rl218): rl218 tasks: fix schema-mapper and meeting-scheduler, add listening-recap, timesheet-invoice, run-splits
- Merged: yes
- What changed: verifiers/generator.py removed; the verifiers no longer recompute EXPECTED from the seeded generator but read the case's own CSV in use-cases/files/<case>/ and decide each column with a new solver, verifiers/columns.py (header first: a clear header names the field or a non-field; a vague or opaque header leaves a group of fields and the values decide; a column the reading leaves undecided, or two columns on one field, makes expected() refuse the case). verifiers/vocab.py rewritten as the header vocabulary columns.py reads; mapping.py and verifier_001-005 rewritten to call it. Cases 006-010 added: 006 a German shop export (semicolon CSV, kunden_export.csv), 007 a Salesforce contacts report, 008 an order system with only numbered fld_xx headers, 009 a Spanish gym member list, 010 a French partner export. SKILL.md, env/ and cases 001-005's prompts and files unchanged; EXPECTED of 001-005 is the same as before the PR.
- Review points it touches: Verifier, Reasonable: the review's reason says the expected lines come from the seeded generator in verifiers/generator.py; that file is gone and EXPECTED is now computed from each case's CSV by columns.py. Verifier, Corner cases: the new solver refuses a case it cannot decide or one with two columns on one field. Task prompt: five more prompts (006-010), from a German shop owner, a marketing team, an old order system, a Spanish gym manager and a forwarded French partner note.
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Technical: a data team's import step, not an everyday need | Still holds; the PR added cases and a new solver but did not change what the task is |
| Task prompt | Natural ("We're importing a French partner's customer list into our CRM…") | Natural and more varied: 006 "Hallo! I run a small online shop in Freiburg … Excel saved it", 008 "Our old order system only exports numbered columns, no real names" |
| Skills | 14 fields, read header and values together, non-field headers unmapped, `<answer>` lines | Unchanged (SKILL.md not touched by the PR) |
| Verifier | Expected lines from the seeded generator (verifiers/generator.py) | Computed by columns.py `mapping()` from each case's own CSV (header vocab in vocab.py, then values); it refuses a column it cannot decide or two columns on one field (columns.py:241, :245). All 10 keys compute; 001-005 keys are unchanged. Header judgments in vocab.py the skill only implies through its general rule: DNI and Cuota mensual are non-fields (vocab.py:344-345), Provincia is `state` (vocab.py:198) |
| Use cases | 001-005 | 001-010. 006 (German semicolon CSV, `Name` holding surnames → last_name, Bonuspunkte unmapped), 007 (Salesforce report: Salutation, Lead Source, Last Activity unmapped), 009 (Spanish gym: DNI and monthly fee unmapped, Total pagado is lifetime_value), 010 (French: Dernière connexion, Société, Points fidélité unmapped, CA total) differ in substance from 001-005 and each other, with realistic headers. Weak: 008 (see below) |
| Difficulty | Medium | Medium; 006/007/010 have mostly clear headers in a known vendor or language layout, so they are likely easier than 001-005 |

- Open points from the staff review: none raised (Corner cases "None found"); the review's Verifier reason naming verifiers/generator.py is out of date, as the PR section says.
- New problems:
  - Case 008's `fld_06` (dates 2012-2020, opaque header, from an "old order system") is keyed `signup_date`, but such a column could as well be a last-order date, which the skill says is not imported; with no header the values cannot tell the two apart. The solver forces the choice by dropping `unmapped` for opaque headers (columns.py:171 allows both, columns.py:222 removes `unmapped`). Fix: make the dates fit only a signup (e.g. a header that hints it, or another column that rules out the alternative), or drop the column.
  - The new cases' values are still generated, not real: 006's PLZ and city do not match (79951 and 79615 "Freiburg", 8461 "Graz"); harmless to the answer, since postal_code and city are decided by header.
- **Suggested decision: technical** — The task still fits technical; the verifier is now computed from each case's own file and the new cases add real variety. Case 008's ambiguous date column should be fixed before a sweep.
