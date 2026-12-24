# [ ] json-schema-migration

**Decision: Drop. A general coding exercise: converting user records field by field (trim, lower-case, map yes/true/1 to true, a blank country to US) into a "v2" format the student invented, which any model can do with a short script without the skill**

Author: James Vescovo (JamesVescovo24)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: data cleaning, user records

Skill summary: It converts legacy user records from an old export into a newer, cleaned and properly typed user format

Background (non-technical general description): When software changes how it stores data, old records have to be converted to the new format, with fields cleaned and given proper types. Here user records from an old system are moved to a newer version of their data layout. Developers and data engineers do this kind of migration when upgrading a system

## [ ] Task prompt

- Example: We're moving our users table to the new v2 schema. The old export is attached. Can you convert it and write users_v2.json?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the company's own legacy user fields and the v2 schema
    - Why bundle: Anyone moving user data to a new schema can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any legacy user export in this format
- Reasonable: No
  - Reason: The target format is invented, and the conversion is a general coding exercise
- Why this specific skill: The exact cleaning of each field (whitespace, case, the yes true 1 rule, the US default) is set by the skill
- Could other common skills do it: No
  - Reason: The v2 schema and its field rules exist only in the skill, so a common skill would have to guess them

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the users_v2.json the prompt asks for. The expected records are computed from the case's export by the conversion in verifiers/migrate.py, read as CSV, JSON or JSON Lines. The keys, types and order are stated in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares every key, value and type of every record in order
- Corner cases: The key splits names on any Unicode whitespace (migrate.py str.split), including a no-break space, while the skill says spaces and tabs, so the two could differ on such a name. No case data holds one. A UTF-8 BOM in a CSV would break the key's reader, but no case file has one

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #85 (JamesVescovo24, jv88): jv88: extend and validate five tasks with cases 006–010

- Merged: yes (the merge keeps staff's removal of dependency-ordering)
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py) (two record versions in one file, accounts with profiles and addresses in three files, a file of later edits, members nested under employers); SKILL.md describes these exports; the converter verifiers/migrate.py handles them
- Review points it touches: Decision (drop: a general field-by-field conversion into an invented v2 format): not addressed; the target format is still the student's own. Verifier: the 10-case check passes on the merged branch
- Your update:
