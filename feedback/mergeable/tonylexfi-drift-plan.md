# [ ] tonylexfi-drift-plan

**Decision: Mergeable into schema-mapper, which is kept in [technical/schema-mapper.md](../../appendix/stale/feedback/technical/schema-mapper.md). Same job (fitting an incoming data file into an existing table): schema-mapper matches the columns, this one plans what to do when they have changed (keep, add, widen the type or hold back), with BigQuery schemas; developer-only data-pipeline work. The author gets credit**

Author: tonylexfi
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: planning, data schema management

Difficulty: TBA
  - Reason: TBA

Skill summary: When a new batch of data arrives with columns that differ from the stored table, it plans for each column whether to keep it, add it, widen its type or hold it back, without changing anything

Background (non-technical general description): Data teams load new batches of data into database tables that have a fixed schema, meaning a defined list of fields and their types. Over time incoming data can drift, with new fields, changed types or odd values, and an engineer must decide how to handle each field before loading. The schema format used comes from BigQuery, Google's cloud data warehouse

## [ ] Task prompt

- Example: Our meter_readings table has id as a required integer, load as a nullable integer, region as a nullable string, active as a required boolean, notes as a nullable string and site_code as a required string. The vendor sent a new batch, it's attached. Before I load it, what should happen to each field?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: The skill assumes the BigQuery bq show --schema format and the team's own action and reason words (retain, add_nullable, widen_number, quarantine)
    - Why bundle: Any data engineer loading batches can use it, and it can work together with other data pipeline skills
- Unique and specific to the task prompt: No
  - Reason: It works for any table schema and batch file
- Reasonable: Yes
  - Reason: Checking a batch against the table before loading it is a real need
- Why this specific skill: The plan depends on the team's own decision order and action and reason names
- Could other common skills do it: No
  - Reason: Other skills cannot know the action and reason names or the order of checks (nulls first), which exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the plan for every field as the prompt asks. The expected lines are computed by drift.expected from the case's schema file (or the schema typed from the prompt) and a profile of the batch file (drift.py:profile). The field lines are stated in the skill
- Too vague, what it would miss: Not too vague; every field line is compared exactly, including the reason
- Corner cases: Extra spaces inside a line are collapsed and accepted. A nested object or a REPEATED mode would raise an error in the verifier, but the skill does not cover them and the cases have none. None found otherwise

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #83 (tonylexfi, am555): am555/fs72: claude-onepass harness, its comparison on all ten tasks, and the team report
- Merged: yes, with the conflict resolved by keeping the staff deletion of tasks/catalog-every-source (its files from the PR were removed); benchmark/config.yaml and run.py keep both openai/gpt-oss-120b and the PR's qwen/qwen3.7-flash, and harnesses/claude-onepass and reports/am555/, reports/fs72/ are in. Checks on the merged result: uv run ruff check . passes; ./run.sh check fails only on "use-cases/ must hold exactly 001.json ... 005.json" (expected for a 10-case task), and check with its case list widened to 001-010 in memory passes every check, all 10 cases
- What changed: use-cases/006-010.json added with a JSONL batch each (006, 008, 009 also attach a bq schema JSON; 007 and 010 state the table schema in the prompt), verifiers/verifier_006-010.py added, each computing EXPECTED with the existing drift.answer from the schema and drift.profile of the batch. Case 008 covers BIGNUMERIC and BOOL types, a required field sent only as nulls and quoted booleans. Skill and drift.py unchanged
- Review points it touches: Decision (mergeable into schema-mapper): the PR adds cases only; it does not address the merge into schema-mapper. Verifier, Corner cases: no nested object or REPEATED field added that the review flags as raising an error. Task prompt: five more prompts
- Your update:

### PR #77 (tonylexfi, am555): tonylexfi tasks: use cases 006–010 for five tasks (am555)

- Merged: yes
- What changed: cases 006–010 (use-cases/006–010.json, their files/006–010/, verifiers/verifier_006–010.py): numbers written with an exponent, fields renamed with capitals and a leading underscore, quoted booleans, a required field sent only as nulls, a forty-record batch with three faults, an age written as the text "null"; skill and solver unchanged
- Review points it touches: Task prompt: five more examples, some giving the table schema in words, some as a bq schema file. Verifier: the official `./run.sh check` reports only the expected "exactly 001.json ... 005.json" problem, and the same check with CASES widened to 001–010 in memory passes all 10 cases. Decision (mergeable into schema-mapper): unchanged by this PR. Difficulty: PR reports Codex 9/10 right, 4.7 mean tool calls
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | Mergeable into schema-mapper (same job: fitting an incoming data file into an existing table; developer-only data-pipeline work) | Still holds: the PRs add cases 006-010 only and do not change the job or address the overlap with schema-mapper |
| Task prompt | Natural, e.g. 001 (meter_readings schema in words, vendor batch attached) | Still natural, e.g. 009: "Our 3PL switched warehouse systems last week, and attached is the first full day of shipments from the new one...". 007 and 010 state the schema in plain words ("a required whole number", "true or false"); 006, 008, 009 attach a bq schema file. None names the action or reason words |
| Skills | Both custom and bundle; bq schema format, the team's action and reason words, nulls checked first | Unchanged (`git diff 5e473e8e4 HEAD` touches no skill file) |
| Verifier | drift.expected computed from the case's schema (file or typed from the prompt) and drift.profile of the batch; every line compared exactly | Same for 006-010: each verifier calls the unchanged drift.answer on schema_file(...) or stated(...) and profile(...) of the case's own JSONL. The typed schemas of 007 and 010 match their prompts. It checks no rule the skill leaves out |
| Use cases | 001-005 | 001-010, with realistic data and no template. 006: an exponent (`1e3`) widens lux, a nullable field sent only as nulls is retained, a new field mixing integers and numbers is added. 007: renamed `Email` and `Region`, `_synced_at` (character order puts capitals first; `email` becomes optional_absent). 008: a required field sent only as nulls (null_violation, not required_absent), quoted booleans, a new field mixing integers and strings (type_conflict). 009: forty records with one missing key, one `"1,250"` weight and one `2.5` eta. 010: an age written as the text `"null"`. Weak: 010 is thin; its empty-string comments change nothing (comment is nullable either way), leaving one type conflict and one new field |
| Difficulty | TBA | Medium-easy: each case is a profile of a short file and fixed rules; the traps are exact-name matching, character-order sorting and needles in 009. The PR reports Codex 9/10 right |

- Open points from the staff review:
  - Mergeable into schema-mapper: still open; schema-mapper is now in [technical/schema-mapper.md](../../appendix/stale/feedback/technical/schema-mapper.md) and this task is unchanged in kind.
  - Corner cases (a nested object or a REPEATED mode raises an error in drift.schema_file, drift.py:85, and drift.kind_of, drift.py:104): still unstated in the skill; no new case has one, so no case fails.
  - Difficulty and Reason: still TBA.
- New problems: none that make an answer wrong. Every expected answer for 001-010 was recomputed with drift.py; `./run.sh check task=tonylexfi-drift-plan` reports only the expected "exactly 001.json ... 005.json" problem.
- **Suggested decision: mergeable** — The new cases are distinct and correctly computed, but they do not change what the task is, so the merge into schema-mapper still stands.
