# [ ] contact-deduplicator

**Decision: Revise. The need and the export files are real, but the skill treats +1 212 555 0199 and 212-555-0199 as different numbers because it only strips symbols and never handles the country code, which a real user would call wrong. Compare phone numbers the real way with a standard library (Google's libphonenumber, pinned, with the region the export implies), so the same number written with or without its country code matches, and the answer stays exact**

Author: SAMMYBOOOOM
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: matching, contact management

Difficulty: TBA
  - Reason: TBA

Skill summary: Given a contacts file exported from a phone, Outlook or Google, it finds the people saved more than once: two entries are the same person when they share an email address or a phone number (names alone never count), and it lists each group of duplicates and how many entries they cover

Background (non-technical general description): Over the years the same person often ends up in an address book two or three times, for example once from an old phone as "Alice Johnson" and once from email as "A. Johnson". Before switching phones or moving a company's contacts to a new system, people want to find these doubles and merge them. Phones, Outlook and Google Contacts can all export the address book as a file, which is what the user attaches

## [ ] Task prompt

- Example: I exported my phone's contacts, the file's attached. I'm pretty sure some people are in there two or three times. Which ones are duplicates?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows its own matching rules: emails lowercased, phones reduced to digits without changing country codes, names never count
    - Why bundle: Anyone with a contacts export can use it, and it can work together with other contact or CRM skills
- Unique and specific to the task prompt: No
  - Reason: It works for any vCard or CSV export
- Reasonable: No
  - Reason: People do need to find duplicates, but the skill treats the same phone number with and without its country code as two numbers, which a real user would call wrong
- Why this specific skill: The groups depend on its normalization and chaining rules
- Could other common skills do it: No
  - Reason: Other skills would likely match on names or add country codes, and the skill's rules are not in the prompt

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the groups and total the prompt asks for. The expected answer is computed by deduplicate_contacts.py from each export, parsed in contacts.py. The Group and Total lines are stated in the skill
- Too vague, what it would miss: Not too vague; every group, every position and name and the total are compared exactly
- Corner cases: For the Outlook CSV the verifier reads only Mobile Phone (Business Phone is empty in the file), and the skill does not say which column is the phone; lines are compared with no whitespace normalizing, so a doubled space is rejected

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #49 (as620-rgb, as620 and yh207): Add use cases 006-010 to the ten tasks of as620 and yh207
- Merged: no: the PR's contact-deduplicator cases 006-010 were written against the student's solver from before the staff rebuild (commits 020d2087e, f5389ceca: phone numbers compared with libphonenumber in E.164, read in the person's country). Their verifiers call contacts.expected(case, file[, columns]) without a region, and the PR states its case 009 expects phones with and without +1 not to match, the rule the staff fix replaced. On the merged branch `./run.sh check` with cases widened to 001-010 fails on contact-deduplicator 006-010 (verifier_010.py: AttributeError: 'tuple' object has no attribute 'upper' in phonenumbers.parse; 006-009 fail to load). The PR is merged whole or not at all. The other nine tasks' cases pass the stock check (only the expected 001-005 line) and the widened check.
- What changed: added use cases 006-010 (an iPhone vCard, a Google export, an Outlook export, a Mac vCard, a Google export with Lisbon and Tokyo numbers; verifier_006.py-010.py calling contacts.expected(case, file) or with a column tuple, with no region).
- Review points it touches:
  - Decision (revise: compare phones with libphonenumber in E.164, read in the person's country): already done by staff on the branch; the PR's cases predate it and its case 009 is described as phones with and without +1 not matching, the rule the staff fix replaced.
  - Verifier: the new verifiers do not load against the rebuilt contacts.py (no region argument).
- Your update:

### PR #50 (as620-rgb, as620 and yh207): pi-sketch and pi-sketch-v2: pi with a streaming file profile (reservoir sampling, KMV, Count-Min), and our report
- Merged: no: the PR is stacked on #49 and carries its commit f792c8cce (the same cases 006-010), so merging it brings in #49's contact-deduplicator cases, which fail against the staff-rebuilt solver (widened `./run.sh check task=contact-deduplicator` on the merged branch: cases 006-010 fail to load). Its own commits add harnesses/pi-sketch, harnesses/pi-sketch-v2 and reports/as620/ and change no task.
- What changed: for this task, the same use cases 006-010 as PR #49 (no other change).
- Review points it touches: as for PR #49 above.
- Your update:
