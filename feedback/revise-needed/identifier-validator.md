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

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (a lowercase French IBAN, a Dutch IBAN with wrong length asking for the right check digits, an ISBN-10 to convert to ISBN-13, a hand-filled vendor sheet of IBANs and ISBNs, two Irish IBANs from duplicate invoices; verifier_006.py-010.py). Skill, cases 001-005 and the shared solver unchanged.
- Review points it touches:
  - Decision (revise: hyphens in an IBAN and the word ISBN are kept as characters, so three valid numbers in cases 001 and 005 are called invalid): not addressed; the skill and solver are unchanged.
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
