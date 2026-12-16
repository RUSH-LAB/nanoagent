# [ ] identifier-validator

**Decision: Revise. The need is real (checking bank details before payroll or a refund, or an ISBN before an order), but the skill keeps hyphens in an IBAN and the word "ISBN" as characters, so three valid numbers (case 001's DE77-3705-0198-1904-2873-15, and BE79-0682-4375-1933 and "ISBN 978-1-84195-431-8" in case 005) are called invalid, which would mislead a real user. Remove hyphens and an "ISBN" label the way real checkers do, and recompute the answers**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, banking and book identifiers

Difficulty: TBA
  - Reason: TBA

Skill summary: Someone asks whether a bank account number (an IBAN, used for international payments) or a book number (an ISBN, the number under a book's barcode) is real or mistyped; it checks the number's length, its country and its built-in check digits, which catch typing mistakes, says why it fails if it does, and gives the check digits it should have had; for example, ISBN 978-1-285-71455-0 for a calculus textbook fails, because its last digit should be 4, not 0

Background (non-technical general description): An IBAN is the international bank account number format used for payments across many countries, and an ISBN-13 is the standard number that identifies a book. Both end in check digits, which catch typing mistakes. Banks, payment systems, booksellers and libraries validate these numbers before using them

## [ ] Task prompt

- Example: A new contractor emailed me her bank details for payroll, and she wrote the IBAN as DE77-3705-0198-1904-2873-15. Our payroll system keeps refusing it. Is it actually valid?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who checks IBANs or ISBN-13s can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any IBAN or ISBN-13
- Reasonable: No
  - Reason: People do check bank details and ISBNs, but the skill calls valid numbers written with hyphens or an "ISBN" label invalid, which would mislead a real user
- Why this specific skill: The order of failure reasons, the normalising rules and the check digit output are set by the skill, and the country lengths are in its CSV
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for. The expected answer is computed by the student's validate_identifier in verifiers/validate_identifier.py from the identifier pasted in each verifier or from the case's sheet. The four lines or results.csv columns are stated in the skill's Output format. The IBAN length table is copied into the code rather than read from the skill's CSV
- Too vague, what it would miss: Not too vague; it compares normalized text, valid, reason and check digits exactly
- Corner cases: results.csv is compared line by line as text (identifiers.py:57), so a CSV written with quotes or different quoting for the same cells would be rejected. Hyphens inside an IBAN stay as characters as the skill says. The expected key uses a table in the code that must match iban-lengths.csv, which nothing checks

Feedback from human on verifiers:

TBA
