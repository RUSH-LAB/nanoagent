# JSON Schema Migration

[Verifier prompt index](README.md)

These messages cover JSON types, duplicate keys and migration rules. [H2570](json-schema-migration.md#h2570) also begins the Dependency Ordering review. I shortened the prompts for cases 006–010 to remove instructions already in the skill. The change appears in commit `d1a2c850b`. I found no record of a separate request to Claude Code for this edit.

**Development messages**  [H2128](json-schema-migration.md#h2128), [H2275](json-schema-migration.md#h2275), [H2302](json-schema-migration.md#h2302), [H2570](json-schema-migration.md#h2570)

## H2128

**Review JSON type and structure checks**

Source file · `03-json-schema-migration/evidence/2026-12-12-initial-review/review-request.txt`

````text
# JSON Schema Migration — Initial Task Review

SQL Query Repair and Invoice Reconciliation have completed their difficulty pilots and are approved.

- SQL Query Repair: 40f48816, hard, 6.9 mean tool calls, 10/10 correct.
- Invoice Reconciliation: 701b125b, medium, 4.0 mean tool calls, 10/10 correct.

Do not modify either completed task.

Due to unexplained OpenRouter charges, all paid benchmark runs are suspended until I resolve the API key issue. Do not access, print, or modify my credentials.

We are beginning the read-only review of JSON Schema Migration.

## 1. Starting state

Read the current README.md, announcement/final-project.md, announcement/handoff.md, and official write-task skill.

Confirm the working tree is clean, the branch is comp580-restart-tasks, and JSON Schema Migration's hash remains 4b851188.

## 2. Review the original five cases

Inspect the prompts, skill, attachments, environment, and verifiers against the official Section 6 authoring checklist.

For each case, explain:

- The original and target JSON structures.
- Required transformations.
- Rules for preserving identifiers, values, and data types.
- Treatment of missing fields, null values, and nested structures.
- Required output format.
- Whether the expected result is computed from the actual supplied inputs.
- Any ambiguity or verifier weakness.

Pay particular attention to whether the verifier correctly distinguishes:

- JSON null from a missing field.
- Numbers from numeric strings.
- Booleans from integers.
- Empty arrays from empty objects.
- Ordered arrays from unordered object properties.
- Duplicate or missing records.
- Preserved fields from fields that must be transformed.
- Valid JSON from malformed output.

Only enforce distinctions supported by the existing task requirements.

Use focused offline tests to confirm substantive defects. Avoid unnecessary stress testing.

## 3. Recommend five additional case concepts

Suggest five realistic, distinct JSON migration scenarios.

Consider opportunities involving:

- Nested records and structural transformations.
- Data-type conversion and identifier preservation.
- Schema evolution between software versions.
- Multiple related JSON documents.
- Similar records containing meaningful changes.

My research hypothesis remains that replacing repeated structured data with short references could reduce token consumption while maintaining task correctness.

Design useful migration tasks independently of the desired experimental outcome. Do not manufacture repeated tool responses or require unnecessary tool calls.

For each proposed concept, describe the business scenario, inputs, transformation rules, expected output, deterministic verifier, computational challenge, and potential relevance to the hypothesis.

Do not write the finished user prompts. I will personally author them.

## 4. Report and stop

Return:

- Original case summary.
- Checklist compliance.
- Confirmed verifier defects and evidence.
- Necessary corrections versus optional improvements.
- Five proposed additional case concepts.
- Decisions requiring my approval.
- Confirmation that all five task hashes remain unchanged.

Save review evidence outside the task directory.

This is a read-only review. Do not modify task files, create cases, stage, commit, push, invoke benchmark models, or implement the Pi harness.
````

## H2275

**Duplicate keys**

Source file · `03-json-schema-migration/evidence/2026-12-12-approved-concepts/approval.txt`

````text
I approve all five proposed JSON Schema Migration concepts.

Preserve the existing users_v2.json output format, original five prompts, attachments, expected results, and migration rules.

I approve narrowly scoped, backward-compatible skill and verifier extensions for the new cases.

Do not introduce a universal rule that treats every missing or null field as blank. User identifiers must remain valid, exact integers. Define missing and null behavior for other fields according to the approved case requirements.

For mixed schema versions, the explicitly identified record version determines which fields are authoritative.

For linked files, the accounts file determines the output records and their order. Numerically equivalent identifiers match. Ignore unrelated profile and address records.

For partial updates, distinguish omitted fields from explicit null values. Apply updates in the supplied order before performing final normalization. Keep user identifiers immutable.

For damaged data types, preserve exact identifiers and distinguish numeric postal codes from textual postal codes. Normalize country before applying any US postal-code padding.

For nested members, apply inheritance before final normalization and country defaults.

I approve fixing the duplicate-key flaw in submitted JSON. Confirm that this does not change any legitimate original answers.

Keep validation focused. Do not expand the scope into unrelated parser or resource-limit repairs. Avoid malformed source data requiring unstated business rules.

The proposed dataset sizes are acceptable as flexible guidelines. Do not manufacture repeated tool responses.

I will personally write the five new prompts. Wait for those prompts before implementing cases or changing the skill and verifiers.

Do not run benchmark models, access credentials, commit, push, or modify another task.
````

## H2302

**Migration tests**

Source file · `03-json-schema-migration/evidence/2026-12-12-new-cases-006-010/implementation-request.txt`

````text
/write-task json-schema-migration

Implement and validate my approved JSON Schema Migration cases 006–010.

## Project context

Work in ~/student-benchmark-restart on comp580-restart-tasks.

Follow README.md, announcement/final-project.md, announcement/handoff.md, and the official write-task skill.

Confirm the starting task hashes:

- SQL Query Repair: 40f48816
- Invoice Reconciliation: 701b125b
- JSON Schema Migration: 4b851188
- Dependency Ordering: aa8ca863
- Log Failure Detection: 60384287

SQL and Invoice Reconciliation are completed. Do not modify them.

My research hypothesis remains unchanged: if an agent sees the same structured data a second time, replacing the repeated data with a short reference could reduce tokens while maintaining task correctness.

Paid benchmark runs remain suspended. Do not access, print, or modify my API credentials.

## 1. Preserve the original five cases

Run the official checker offline before making changes.

Preserve the original five prompts, attachments, legitimate expected answers, and migration rules.

Keep the existing users_v2.json output contract: an array of records containing exactly the six existing target fields, with the required types and record ordering.

Do not correct unrelated names, postal codes, or geographic inconsistencies in the original datasets.

## 2. Approved shared skill and verifier extensions

Make narrowly scoped, backward-compatible changes supporting the new cases.

Use shared normalization and transformation helpers rather than duplicating entire solvers.

Preserve exact integer identifiers. Never silently truncate a fractional identifier or convert a large identifier through floating-point arithmetic.

Do not introduce a universal rule treating every missing or null field as blank.

Where the new cases permit missing or cleared fields:

- Name: empty string.
- Email: empty string.
- Active status: false.
- Postal code: empty string, unless inherited.
- Country: apply inheritance where required, then the existing US default.

For partial updates, distinguish an omitted field from an explicitly null field before normalization.

For nested records, apply inheritance before final normalization and country defaults.

Fix the confirmed duplicate-key flaw in submitted JSON. Reject duplicate object keys rather than silently accepting the last value.

Do not undertake unrelated parser or resource-limit changes.

## 3. Dataset construction

Create realistic datasets using approximately 15–20 user records per new case where appropriate. Treat this as a flexible guideline rather than a quota.

Use varied names, countries, identifiers, and input values.

Include meaningful boundary cases without introducing malformed source data or undefined business rules.

Every attachment must serve a legitimate purpose. Do not artificially duplicate files, insert unnecessary filler, or force repeated tool calls to favor my research hypothesis.

Document exact source schemas, file roles, and case-specific transformation rules in the shared skill where they are not sufficiently established by the prompt or input structure.

## 4. Case-specific requirements

### Case 006 — Mixed Schema Versions

- Supply one JSON export containing both schema versions.
- Each record has an explicit version indicator.
- Version 1 uses the original flat fields.
- Version 2 combines first_name and last_name and reads email, zip, and country from nested contact information.
- Both versions use top-level id and active fields.
- The declared record version determines the authoritative fields.
- Include conflicting legacy fields in some version 2 records.
- Do not let stale legacy values override authoritative version 2 fields.
- Preserve every member and the original record order.
- Make the exact version indicator and nested field names discoverable to the agent.

### Case 007 — Three Linked Files

- Supply clearly named accounts, profiles, and addresses JSON files.
- The accounts file determines the output membership and record order.
- Match profiles and addresses by numerically equivalent account IDs.
- Include string identifiers with leading zeros and corresponding integer identifiers.
- Do not remove leading zeros from postal codes.
- Use the primary address when present; otherwise use the first address associated with that account in the addresses file.
- Include accounts with no address, no profile, and no primary address.
- Ignore unrelated profiles and addresses.
- Use empty strings for missing names, emails, and postal codes.
- Use US for missing country information.
- Avoid ambiguous duplicate profiles or multiple primary addresses for one account.

### Case 008 — Export Plus Later Edits

- Supply an original registration export and an ordered edit file.
- Every edit identifies an existing member.
- Edits may change one or several non-identifier fields.
- Apply edits in the supplied order.
- An omitted field retains its previous value.
- An explicitly null field clears its previous value.
- Apply the existing normalization rules after all edits.
- Include multiple edits to the same member, with some overwriting earlier edits.
- Include examples of clearing name, email, postal code, country, or active status.
- Preserve original membership, identifiers, and record order.
- Do not introduce additions, deletions, or identifier changes.

### Case 009 — Damaged Data Types

- Supply JSON records with both numeric and textual postal codes.
- Restrict numeric postal codes to valid nonnegative US ZIP-code values that fit five digits.
- Include numeric postal codes whose country defaults to US.
- Normalize country before deciding whether to pad numeric postal codes.
- Convert numeric US postal codes into five-character strings with leading zeros.
- Preserve textual postal-code characters after trimming whitespace, even when the text contains fewer than five characters.
- Include textual non-US postal codes.
- Include multiple distinct integer identifiers above 9007199254740991.
- Preserve those identifiers exactly as integers, without rounding or converting them to strings.
- Preserve original record order.

### Case 010 — Nested Members

- Supply a JSON export containing employers and their nested members.
- Flatten members into one output record per member.
- Preserve employer order and member order within each employer.
- Do not produce records for employers themselves.
- Include an employer with no members.
- A member's nonblank postal code or country takes precedence over the employer's corresponding field.
- Missing, null, empty, or whitespace-only member values inherit the corresponding employer values.
- Evaluate postal-code and country inheritance independently.
- If neither member nor employer provides a postal code, use an empty string.
- If neither provides a country, use US.
- Apply inheritance before final normalization.
- Include examples of members inheriting only one of the two fields.

## 5. Approved case prompts

Copy only the following natural-language paragraphs into the corresponding JSON prompt fields.

Do not include the case headings, test descriptions, or research commentary. Do not rewrite the paragraphs.

### 006

The membership software at the climbing gym recently upgraded and now contains members from both systems. Can you move everyone into users_v2.json? Version 1 contains records from the old software in the original format. Version 2 combines the first_name and last_name into the member’s full name, with the email, zip, and country stored as contact information. Both versions should store the id and active at the top level. Some records still contain outdated fields from the old system, so use version 2 fields for those records. Keep every member in original export order.

### 007

I’m migrating our bookstore's customer accounts into a new system. Our previous software exported accounts, customer profiles, and addresses in three separate files. Combine them into users_v2.json. Accounts contains the account ID and active status, profiles contains customer names and email addresses, and addresses contains the postal code and countries. Match records by account ID, treating leading zeros as insignificant. Use the primary address when possible, otherwise, use the first address listed for that account. Keep every account in order according to the accounts file, ignoring profiles or addresses belonging to other accounts. Leave missing names, email addresses, and postal codes empty. The default country is the US.

### 008

Our sports team exported its registration records before we could update the member information. I’ve attached the original export and a separate file containing the needed edits. Can you apply these changes in an updated users_v2.json file? Each edit identifies an existing member by their ID and contains the fields that were changed. Apply the edits in the order they appear. Fields not included in the edit should contain their previous value. Fields set to NULL should be cleared automatically. Apply usual migration rules after all edits have been applied. Keep the original membership list, IDs, and record order intact.

### 009

On our food bank’s export script, I accidentally converted some US postal codes into numbers without their leading zeros. Can you migrate the user records into users_v2.json while correcting this issue? Normalize each country, defaulting blank countries to the US, and convert numeric US postal codes into five-digit text by restoring any missing leading zeros. Postal codes already stored as text should retain their original characters, even if they are fewer than 5 characters, after trimming the whitespace. Some ID’s are unusually large; preserve their exact numerical values as integers without rounding or converting to text. Keep records in their original order.

### 010

Our workspace program exports participants grouped under employers. We need an individual user record for every participant before exporting the data into a new system. Convert the attached export into users_v2.json. Each employer contains a list of members along with the employer's postal code and country. If either value is missing, null, or blank, use the corresponding employer value instead. Handle these fields independently so a member may provide one without the other. If neither has the postal code, leave it empty. If neither has the country, default to US. Preserve the order of employers and the order of members within each employer. Employers themselves should not become user records, and employers without members should contribute no records.

## 6. Offline validation

Compute expected results deterministically from each case's original input attachments, never from source files modified by the agent.

Do not hardcode expected records or use an LLM as a judge.

Validate all ten cases, including:

- Correct output files.
- Missing or malformed output files.
- Missing, extra, or duplicate records.
- Duplicate JSON object keys.
- Incorrect output fields or field types.
- Boolean values incorrectly represented as integers.
- Integer identifiers incorrectly represented as strings or floats.
- Incorrect record ordering.
- Loss of leading zeros in textual postal codes.
- Incorrect padding of numeric US postal codes.
- Loss of large-integer precision.
- Using stale legacy fields instead of version 2 fields.
- Incorrect account-ID matching.
- Incorrect primary-address selection.
- Including unrelated profiles or addresses.
- Treating omitted update fields as null.
- Ignoring intermediate or later updates.
- Incorrect inheritance of member information.
- Including employers as user records.
- Changes to original input records that must change the expected result.

Ensure the original five cases retain their correct expected answers and legitimate historical verdicts.

Run the original-five official checker in an isolated copy. Validate the new cases using the benchmark's loading and judging functions and the authoring checklist.

Do not modify the benchmark checker to circumvent its five-case restriction.

Run Ruff and git diff --check. Keep validation focused and offline.

## 7. Evidence and review bundle

Preserve the implementation request, design decisions, validation scripts, results, and patch in a new directory under:

~/comp580-report-evidence/json-schema-migration/

Keep development evidence outside the hashed task directory.

Create a small review ZIP containing all intended JSON Schema Migration task files, including original and new cases, and a manifest with file paths, sizes, and SHA-256 checksums.

Include intended new untracked files. Report the current task hash and anticipated complete hash after staging.

Do not stage files yet.

## 8. Completion summary

Report:

- Files added and modified.
- Shared skill and verifier changes.
- Attachments and dataset sizes for each new case.
- Validation results for all ten cases.
- Confirmation that the five approved prompts are unchanged.
- Confirmation that original prompts, attachments, and legitimate expected answers are unchanged.
- Remaining ambiguities, limitations, or checklist concerns.
- Current and anticipated staged task hashes.
- Confirmation that the other four task hashes are unchanged.
- Review ZIP location and size.
- Evidence directory.

Complete the implementation and offline validation, then stop.

Do not run paid model calls, launch a pilot, stage, commit, push, open a pull request, modify another task, or implement the Pi harness.
````

## H2570

**JSON checkpoint and workflow review**

Source file · `03-json-schema-migration/prompts/H2570-json-checkpoint-and-dependency-review.txt`

````text
# JSON Schema Migration checkpoint and Dependency Ordering review

The extended JSON Schema Migration task has passed independent review.

All 38 file checksums match, the complete task hash of 4eaa0e3b was independently reproduced, and all 368 independent checks passed.

I accept the punctuation-only change in case 009 and the documented address-selection and inheritance behavior. Do not make further JSON task changes.

Paid benchmark runs remain suspended until I explicitly confirm that the OpenRouter issue is resolved and authorize additional spending.

## 1. Preserve the JSON task

Work in ~/student-benchmark-restart on comp580-restart-tasks.

Confirm:

- Exactly 20 intended JSON Schema Migration files are staged.
- No unrelated files are staged or modified.
- All 38 task files match the reviewed ZIP's checksums.
- Staged and working-tree contents match.
- The benchmark's task_code_hash returns 4eaa0e3b.
- All other task hashes remain unchanged.

Run git diff --cached --check.

If everything matches, create the local commit:

git commit -m "Extend and validate JSON schema migration task"

Record the resulting commit and confirm that the working tree is clean.

The JSON task's difficulty pilot remains pending. Do not declare the task frozen or launch model calls.

## 2. Begin Dependency Ordering initial review

Read README.md, announcement/final-project.md, announcement/handoff.md, and the official write-task skill.

Confirm that the original Dependency Ordering task hash is aa8ca863.

Inspect its original five cases, skill, input files, environment, and verifiers against the official Section 6 checklist.

For each original case, explain:

- The requested dependency-ordering operation.
- Input graph representation.
- Dependency direction.
- Output format and ordering requirements.
- Treatment of multiple valid orderings.
- Treatment of cycles, disconnected components, missing dependencies, and duplicate edges, where applicable.
- Whether the expected result is computed from the supplied inputs.
- Any ambiguity or verifier defect.

Pay particular attention to whether the verifier rejects a legitimate topological ordering simply because it differs from one predetermined ordering.

If the task requires a particular tie-breaking rule, confirm that this rule is explicitly communicated to the agent.

Use focused offline tests to establish actual defects. Avoid extensive stress testing and do not introduce graph-processing requirements unsupported by the original task.

Run the official checker offline without accessing my API credentials.

## 3. Recommend five additional case concepts

Suggest five realistic and distinct Dependency Ordering scenarios that extend the original task.

Consider:

- Multiple independent dependency chains.
- Shared prerequisites.
- Complex dependency relationships.
- Dependencies spread across related files.
- Revised dependency information, where appropriate.
- Cycle handling, only if it fits the existing task contract or a clearly defined extension.

Do not unnecessarily change the nature of the original task.

My research hypothesis remains that replacing repeated structured data with short references could reduce token consumption while maintaining task correctness.

Do not manufacture repeated tool responses, insert artificial filler, or force unnecessary tool calls.

For each proposed concept, describe:

- Business or technical scenario.
- Required attachments.
- Computational challenge.
- Expected output.
- Deterministic verification approach.
- Potential relevance to the research hypothesis.

Do not write the finished natural-language prompts. I will personally author them.

## 4. Return results

Report:

- JSON Schema Migration's new local commit and verified hash.
- Dependency Ordering's original case summary.
- Checklist compliance.
- Confirmed verifier defects and supporting evidence.
- Necessary corrections versus optional improvements.
- Five proposed additional case concepts.
- Decisions requiring my approval.
- Confirmation that all five task hashes remain unchanged from the beginning of this step.

Preserve review evidence under:

~/comp580-report-evidence/dependency-ordering/

The Dependency Ordering review must be read-only.

Do not modify another task, create new cases, access API credentials, run benchmark models, push commits, open pull requests, begin Task 0, or implement the Pi harness.

Stop after presenting the review.
````

# Supporting records

These items are listed separately from the 22 development messages.

## H2452

**My approval of a punctuation change in JSON 009**

Source file · `03-json-schema-migration/evidence/2026-12-12-new-cases-006-010/prompt-009-change.txt`, line 3

````text
Replace the semicolon in 009 with a comma or period if needed. That is a very minor issue.
````
