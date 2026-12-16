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
