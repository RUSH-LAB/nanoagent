# Invoice Reconciliation

[Verifier prompt index](README.md)

These messages cover payment references, corrections, overlapping exports and regression tests.

**Development messages**  [H1596](invoice-reconciliation.md#h1596), [H1705](invoice-reconciliation.md#h1705), [H1732](invoice-reconciliation.md#h1732), [H2740](invoice-reconciliation.md#h2740)

## H1596

**Review the original ledger**

Source file · `02-invoice-reconciliation/evidence/2026-12-12-initial-review/review-request.txt`

````text
# Invoice Reconciliation — Initial Task Review

SQL Query Repair has been completed and approved. Its task hash is 40f48816, its Codex difficulty pilot achieved 10/10 correct answers, and its mean tool-call count was 6.9.

Do not modify SQL Query Repair.

We are now beginning development of invoice-reconciliation.

Read the current README.md, announcement/final-project.md, announcement/handoff.md, and the official /write-task skill.

My original hypothesis remains unchanged: if an agent sees the same structured data a second time, replacing the repeated data with a short reference could reduce tokens while maintaining task correctness.

## 1. Verify the starting state

Confirm:

- Branch: comp580-restart-tasks.
- Working tree is clean.
- Invoice Reconciliation has its original five cases.
- Invoice Reconciliation task hash is a26402eb.
- SQL Query Repair remains at 40f48816.

## 2. Review the original five cases

Inspect their prompts, skill, attached data, environment, and verifiers against the official /write-task Section 6 checklist.

Explain:

- What each original case tests.
- The existing financial and reconciliation rules.
- Whether each verifier computes its expected answer from the actual supplied inputs.
- Whether legitimate alternative answers are accepted.
- Whether plausible incorrect answers can pass.
- Whether any required information is missing or ambiguous.

Pay particular attention to:

- Exact monetary arithmetic.
- Invoice and payment identifiers.
- Multiple payments for one invoice.
- Identical payment amounts belonging to distinct transactions.
- Missing, unmatched, or unpaid invoices.
- Refunds, deposits, and overpayments, where supported by the existing task.
- Malformed and missing answers.

Do not introduce financial rules that the existing task does not establish.

Reproduce any substantive verifier defects using a small number of targeted offline tests. Avoid extensive stress-testing campaigns.

## 3. Suggest five additional case concepts

Suggest five distinct, realistic reconciliation scenarios that extend the original cases.

Consider natural opportunities for:

- Repeated financial exports.
- Reconciling information across different reporting periods.
- Identical records versus records that are similar but have changed.
- Validation of balances after corrections.
- Ordinary reconciliation work without repeated content.

Every attachment must serve a legitimate purpose. Do not artificially duplicate files, require unnecessary reads, or design cases solely to favor my proposed harness.

For each concept, explain:

- The business scenario.
- Necessary input files.
- Computational challenge.
- Expected output.
- How the deterministic verifier would compute the correct result.
- Potential relevance to my research hypothesis.

Do not write the finished natural-language prompts. I will write those myself.

## 4. Return your recommendations

Provide:

- Original case summary.
- Checklist compliance.
- Confirmed verifier defects and supporting evidence.
- Necessary corrections, separated from optional improvements.
- Five proposed new case concepts.
- Decisions requiring my approval.
- Confirmation that the repository and task hashes remain unchanged.

This is a read-only review. Do not modify files, create new cases, run model experiments, incur benchmark charges, commit, push, or begin harness development.

Preserve relevant review evidence outside the task directory.

Stop after presenting your findings.
````

## H1705

**Payment identity and corrections**

Source file · `02-invoice-reconciliation/evidence/2026-12-12-approved-concepts/approval.txt`

````text
I approve all five proposed Invoice Reconciliation case concepts.

I also approve backward-compatible additions to the skill and shared verifier to support multiple payment exports, unique payment references, overlapping exports, corrected payment records, and payments belonging to unlisted invoices.

For cases without payment references, preserve the existing rule that every payment row counts independently.

For overlapping exports, identical records with the same payment reference count once. Records with different references must count independently even when their amounts and dates are identical.

For corrected payments, the explicitly identified newer export replaces the earlier record with the same reference. Corrections are complete replacement records, not incremental adjustments.

Payments belonging to unlisted invoices should be ignored. Do not introduce a mandatory explanation or change the existing output format.

Preserve the original five prompts, attachments and legitimate expected answers. Keep monetary arithmetic exact and do not silently truncate unsupported fractions of a cent.

The suggested data volumes are acceptable as flexible guidelines. Use realistic, varied data without artificial filler or unnecessary repetition.

Leave the answer-block parser unchanged for now.

I will personally write the five additional use-case prompts. Do not implement the new cases or change the skill or verifier until I provide those prompts.

Do not run model experiments, commit, push, or modify another task.
````

## H1732

**Reconcile and test payments**

Source file · `02-invoice-reconciliation/evidence/2026-12-12-new-cases-006-010/implementation-request.txt`

````text
/write-task invoice-reconciliation

Implement and validate my approved Invoice Reconciliation cases 006–010.

## Project context

Work in ~/student-benchmark-restart on comp580-restart-tasks.

Follow README.md, announcement/final-project.md, announcement/handoff.md, and the official write-task skill.

SQL Query Repair is complete at task hash 40f48816. Do not modify it.

The original Invoice Reconciliation task hash is a26402eb. Confirm this before editing.

My original research hypothesis remains unchanged: if an agent sees the same structured data a second time, replacing the repeated data with a short reference could reduce tokens while maintaining task correctness.

## 1. Preserve the original cases

- Preserve the prompts and attachments for cases 001–005.
- Preserve their correct expected answers and existing reconciliation rules.
- Keep invoice identifiers as strings, including leading zeros.
- Preserve the existing answer format and invoice ordering requirements.
- Leave the answer-block parser unchanged for now.
- Do not undertake unrelated verifier repairs.

Run the official task checker before adding the new cases.

## 2. Approved skill and verifier extensions

Make the smallest necessary backward-compatible changes to support:

- Multiple payment exports.
- Unique payment references when those references are provided.
- Deduplication of identical transactions sharing the same reference.
- Replacement of original transactions by explicitly identified corrections.
- Ignoring payments associated with invoices absent from the supplied invoice list.

For files without payment references, every recorded payment row must continue to count independently.

For overlapping exports, records with different references count separately, even when all other fields are identical.

For corrected transactions, use the complete record from the authoritative corrections file. Do not add its amount to the original transaction.

Establish export precedence through clear file names and the stated case requirements, not filesystem modification times or payment dates.

Keep monetary arithmetic exact. Reject unsupported fractional-cent values rather than silently truncating or rounding them. Use well-formed input files with valid monetary amounts.

Do not introduce a mandatory explanation of ignored transactions or change the existing output format.

## 3. Dataset construction

Add cases 006–010 using the exact approved prompt paragraphs provided below.

The example scenarios are design guidance. Create realistic datasets that conform to the existing task's CSV conventions.

Aim for approximately 15–20 invoices and 30–45 payment records per case where appropriate. These are flexible guidelines, not quotas.

Use varied invoice dates, amounts, identifiers, and transaction histories.

Do not add artificial filler, unnecessary duplicate files, or instructions that force repeated tool calls.

Every referenced attachment must actually be supplied.

## 4. Case-specific requirements

### Case 006 — Monthly Payment Plans

- Supply an invoice export and a payment export.
- Include multiple equal installment payments that must count independently.
- Include partially paid, fully paid, unpaid, and overpaid invoices.
- Include identifiers with leading zeros.
- All supplied payment rows represent actual transactions, not future scheduled payments.

### Case 007 — Two Quarters of Payments

- Supply an invoice list and separate first-quarter and second-quarter payment exports.
- Use clearly distinguishable file names.
- Include payments for the same invoice across both quarters.
- Include payments for older invoices absent from the invoice list.
- Include an unpaid invoice and an overpayment.
- Do not introduce an additional reporting cutoff.

### Case 008 — Overlapping Payment Exports

- Supply an invoice list and two payment exports with overlapping date ranges.
- Every transaction has a unique payment reference.
- Include identical records with the same reference in both exports.
- Include records with different references but otherwise identical payment information.
- Include transactions appearing in only one export.
- Repeated references in this case must have identical details. Conflicting versions belong in case 009.
- Preserve the distinction between transaction identity and equal monetary amounts.

### Case 009 — Corrected Payment Records

- Supply an invoice list, original payment export, and authoritative corrections file.
- Use clear file names identifying the original and corrected records.
- Include corrected payment amounts and payments reassigned to different invoices.
- Include original transactions with no corrections.
- Preserve payment dates on some corrected transactions.
- Include at least one reassignment that affects the balances of two invoices.
- Every correction must be a complete replacement record referring to an existing original transaction.
- Do not introduce correction-only references or multiple conflicting corrections for one reference.

### Case 010 — Event Deposits and Transferred Credits

- Supply an invoice export and payment records.
- Include deposits received before the relevant invoice was issued.
- Include refunds represented as negative payments.
- Represent credit transfers using two recorded transactions: a negative amount against the original invoice and a positive amount against the receiving invoice.
- Include an overpaid invoice and an unpaid invoice.
- Calculate balances from the signed transactions without counting transfers separately.

## 5. Approved case prompts

Copy only the natural-language paragraphs into the corresponding JSON prompt fields. Do not include the case headings.

Do not rewrite, shorten, supplement, or otherwise change the paragraphs.

### 006

Our customers have the option to pay their invoices through monthly installments. I've attached our invoice and payment exports. Could you calculate the remaining balance for each invoice? Several customers make identical monthly payments, so please count each recorded installment separately. Only include payments we have actually received, regardless of how many installments are still scheduled.

### 007

I'm preparing our midyear financial review and need the remaining balance for every invoice on the attached invoice list. Our accounting software exported the first and second quarters of payments separately, so I've included both files. Some payments belong to older invoices outside this list. Please reconcile the listed invoices using both payment exports and disregard payments associated with any other invoice.

### 008

Our accounting system generated two payment exports with overlapping date ranges. I'm concerned that some payments are being counted twice when we calculate outstanding balances. Could you reconcile the attached invoices using both exports? Each transaction has a unique payment reference. If the same reference appears in both files, count it only once. Payments with different references should count separately, even when their amounts and payment dates are identical.

### 009

Our bookkeeper discovered several mistakes in the original payment export, including incorrect payment amounts and payments assigned to the wrong invoices. I've attached the original export and a newer corrections file. Could you calculate the updated balance for every invoice? Each entry in the corrections file completely replaces the original transaction with the same payment reference. Keep any original transactions that have no correction. The corrections file is authoritative even when the payment dates haven't changed.

### 010

Our event venue collects deposits before issuing final invoices. We've also issued refunds and transferred existing customer credits between bookings. Could you reconcile the attached invoices and payment records so I can send updated statements to our customers? Deposits received before an invoice was issued still apply to that invoice. Each credit transfer is already recorded as a withdrawal from the original invoice and a payment toward the receiving invoice. Please use those recorded transactions when calculating the remaining balances.

## 6. Verifier implementation and offline validation

Compute the expected answers deterministically from each case's actual starting files.

Do not hardcode expected balance rows or use an LLM as a judge.

Use shared solver functions where appropriate rather than duplicating reconciliation logic across five new verifiers.

Validate all ten cases, including:

- Correct answers.
- Incorrect balances, including one-cent mutations.
- Missing, malformed, and duplicate invoice rows.
- Incorrect invoice identifiers and missing leading zeros.
- Incorrect ordering where required by the existing skill.
- Ignoring equal installment payments.
- Double-counting overlapping payment references.
- Incorrectly merging separate transactions.
- Adding corrections instead of replacing original records.
- Assigning corrected payments to their original invoices.
- Including unrelated payments.
- Ignoring deposits, refunds, or credit transfers.
- Incorrectly hiding negative or zero balances.
- Changes to the original input records that must change the expected answers.

Confirm that the original five cases retain their legitimate expected results and that the shared verifier extensions do not break their behavior.

Run the original-five official checker in an isolated copy after implementation. Validate cases 006–010 using the benchmark's loading and judging functions and the official authoring checklist.

The official checker expects exactly five cases. Do not modify the benchmark checker to bypass this restriction.

Run Ruff and git diff --check.

Use targeted validation. Do not undertake another extensive stress-testing campaign.

## 7. Preserve evidence and prepare a review bundle

Preserve this implementation request, validation scripts, results, and decisions in a new directory under:

~/comp580-report-evidence/invoice-reconciliation/

Keep development notes outside the hashed task directory.

Create a small review ZIP containing all intended Invoice Reconciliation task files, including the original and new cases, plus a manifest identifying the files and their SHA-256 checksums.

Include both tracked and intended new untracked task files. Clearly distinguish the current task hash from the anticipated hash after staging. Do not stage the files yet.

## 8. Return the completion summary

Report:

- Files added and modified.
- Skill and shared verifier changes.
- Attachment lists and data sizes for each new case.
- Validation results for all ten cases.
- Confirmation that all five approved prompt paragraphs are unchanged.
- Confirmation that cases 001–005's prompts and attachments are unchanged.
- Any remaining ambiguities or limitations.
- Current and anticipated staged Invoice Reconciliation hashes.
- Confirmation that the other four task hashes are unchanged.
- Review ZIP location and size.
- Location of preserved development evidence.

Complete the implementation and offline validation, then stop.

Do not run benchmark model calls or pilots. Do not commit, stage, push, open pull requests, modify another task, or implement the Pi harness.
````

## H2740

**Regression checks after revisions**

Source file · `02-invoice-reconciliation/evidence/2026-12-12-prompt-revisions/revision-request.txt`

````text
We are continuing the COMP 580 final project in
~/student-benchmark-restart on comp580-restart-tasks.

The ONLY sources of course requirements are:

announcement/final-project.md

announcement/handoff.md

We are currently completing handoff Step 2.
Task 0 has not started in this restart.

Our current issue is that several use-case prompts repeat rules already established in their shared skills.

Perform the following work offline.

PART 1 — Confirm the current state

1. Report the current branch, HEAD, benchmark version,
   staged files, unstaged files and untracked task files.
2. Confirm the five current task hashes.
3. Confirm the existing SQL and Invoice pilot results
   using their actual result.json records.
4. Preserve all existing work, including untracked
   JSON Schema Migration files.
5. Do not display API keys or other secrets.

PART 2 — Invoice Reconciliation revisions

Work only on invoice-reconciliation.

Apply my finalized wording changes to cases 006–010.
Preserve the existing wording through the following
sentences and remove the subsequent redundant directions.

006:
"Could you calculate the remaining balance for each invoice?"

007:
"Our accounting software exported the first and second
quarters of payments separately, so I've included both files."

008:
"Could you reconcile the attached invoices using both exports?"

009:
"Could you calculate the updated balance for every invoice?"

010:
"Could you reconcile the attached invoices and payment records
so I can send updated statements to our customers?"

Before removing any sentence, verify that the shared skill
and remaining request still determine the intended answer.

Update the shared skill's refund rule to explain that signed
payment entries can represent refunds, deposits and credit
transfers. Negative amounts increase the associated invoice
balance, and positive amounts reduce it. Deposits linked to
an invoice count even when received before its issue date.

Preserve the existing calculation logic.

PART 3 — Validation

1. Preserve cases 001–005 and all starting datasets.
2. Preserve the existing verifiers unless an actual
   correctness defect is demonstrated.
3. Verify that all ten expected answers remain unchanged.
4. Test correct, incorrect, missing, malformed and
   boundary-case answers.
5. Confirm that changing an input in a temporary copy
   changes the computed expected result.
6. Review each revised prompt against the shared skill
   for remaining repetition or ambiguity.
7. Confirm that the five new cases remain substantively
   different from one another and the original cases.
8. Report the complete diff and anticipated new task hash.

Preserve all historical pilot evidence.

Do not start a paid sweep.
Do not modify JSON Schema Migration or the other tasks.
Do not start Task 0.
Do not develop the optimization.
Do not commit, push or open a pull request.

Stop after completing the offline review and provide
a detailed summary for human verification.
````
