# [ ] order-migration

**Decision (suggested by AI): technical. Migrating a legacy SQLite order export into a new schema, or naming the first record that blocks it, is real data-engineering work but a developer's job, not an everyday need; the verifier recomputes the answer and the expected rows from each case's own database, so it is decidable**

Author: Jacob Lieb (jwlieb, jwl10)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: data migration, database validation

Difficulty: Easy
  - Reason: Each export has two to five orders; the work is one short script that walks orders, checks the stated rules in order and copies rows into the schema the supplied tool creates. The traps (duplicate SKUs, empty orders, trailing spaces and accents in SKUs, free items, IDs above 2^32, `true` as a quantity) are each named or hinted in the prompt. The PR's Codex pilot got 10/10 with 10.2 tool calls on average

Skill summary: A store or warehouse moving to a new order importer asks to convert its old order database; the skill validates each order by ascending ID in a fixed order of checks (missing customer, invalid JSON, not an array, item not an object, invalid SKU, quantity or unit price) and reports the first problem record, or, if all pass, builds orders.sqlite with the supplied version 2 schema, copying every customer, order and item line with original IDs and exact values; for example, the repair shop's ticket 794 bills BOLT-M8 at two rates and must keep both lines

Background (non-technical general description): When a business switches to a new ordering system, its old order records have to be copied into the new system's format. Old systems sometimes saved damaged records, such as an order for a customer who no longer exists or an item list that was cut off during a power failure. Before copying anything, someone checks every record; if one is broken, they report exactly which order (and which item line) so the source team can fix it, rather than moving half the data. If everything is clean, they produce the new database file with every record copied exactly

## [ ] Task prompt

- Example: Can you convert the order database from our East Bay warehouse pilot for the new importer? I need the file for tomorrow's handoff.
- Natural or too structured: Natural
  - Reason: Short requests with the export attached and no rules restated. Most prompts name the case's trap as context ("the same fastener can be billed at two rates on one ticket" in 002, "empty orders as quote numbers" in 003, "complimentary samples ... local spelling" in 004, "haven't entered their first purchase" in 006), which reads naturally but gives the edge case away

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It is tied to one legacy layout (customers(id, name), orders(id, customer_id, items_json)), one vendor schema shipped as tools/vendor-schema.sql with its initializer, and an exact reason vocabulary and answer block
    - Why bundle: N/A
- Unique and specific to the task prompt: Yes
  - Reason: It only covers this export format and this importer's version 2 schema
- Reasonable: Yes
  - Reason: Validate-then-migrate with first-failure reporting, original IDs and no partial output is real migration practice. Some lines read as the verifier's edge cases rather than team guidance ("The literals NaN, Infinity and -Infinity are invalid JSON", "from 1 through 9223372036854775807", "valid Unicode text"), but each is a sensible import rule
- Why this specific skill: It fixes the order of checks and the reason wording, so a broken export has exactly one right report, and fixes what a clean migration must contain (schema as supplied, exact types, zero-based line_no, no sidecars, source unchanged)
- Could other common skills do it: Partly
  - Reason: A general SQLite or data-migration skill would copy the rows, but would not give this report order, reason wording, the zero-based line numbering or the rule to publish nothing on a blocked export

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/migration.py project() (:62-83) reads the case's own legacy-orders.sqlite read-only and applies the skill's checks in the stated order to compute the expected answer block and rows. check_handoff() (:159-186) compares the answer lines exactly, checks the source file is byte-for-byte unchanged and that no -journal/-wal/-shm sidecar exists; check_database() (:113-145) checks user_version 2, the schema against vendor-schema.sql (whitespace-insensitive), integrity and foreign-key checks, and every row with its Python types. On a blocked case it fails if orders.sqlite exists. Every rule it checks is stated in SKILL.md
- Too vague, what it would miss: Not too vague; it compares every row and every value's type (an integer stored as text or real fails) and the answer block line by line
- Corner cases: Several skill rules have no case: surrogate code points in a SKU (valid_sku, :35-38), integers beyond 2^63-1 (integer(), :25-28), NaN/Infinity, a non-object item, a non-array payload as the first issue and an invalid SKU as the first issue. Case 010 holds a blank SKU and a non-array payload, but only after the first issue (a negative unit price), so they are distractors. Extra whitespace inside the answer lines (e.g. `Status:  Ready`) fails; the skill's format implies it

Feedback from human on verifiers:


## Updates from student PRs

### PR #67 (jwlieb, jwl10): Add five benchmark tasks for jwl10
- Merged: yes
- What changed: new task. Skill migrate-order-database (validate a version 1 SQLite order export in a stated order of checks and report the first blocking record, or build the version 2 orders.sqlite with the supplied tool skill/migrate-order-database/tools/init_database.py and vendor-schema.sql); env/ with no dependencies; 10 cases, each a legacy-orders.sqlite; the answer is an <answer> block (Ready with counts, or Blocked with order, line and issue) and, when ready, orders.sqlite; solver verifiers/migration.py, whose right_workspace runs the skill's tool to build the made-up right run. Per the PR's Codex pilot: 10.2 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010, six Ready and four Blocked. Ready: 001 plain (4 customers, 5 orders, 10 lines), 002 the same SKU on several lines of one order, 003 empty orders and a customer without orders, 004 accented SKUs, a SKU with trailing spaces, free items and an extra `batch` field, 005 order and customer IDs above 2^32, 006 customers but no orders. Blocked: 007 truncated JSON (order 7985), 008 missing customer (order 71143), 009 `"quantity": true` on line 1 of order 109522, 010 negative unit price on line 1 of order 113007 ahead of a blank SKU and a non-array order. Each case tests a different rule; the data are small hand-made exports with plausible business names (Portside Coffee, Marché St-Laurent, Orchard Materials), not real records, and every export has two to five orders. No `items must be an array`, `item must be an object` or `invalid SKU` case is the first issue anywhere. Weakest: 001 (no trap) and 006 (zero orders, a one-line copy of customers)
- New problems: the prompts name most traps (see Task prompt), which makes the cases easier than the rules suggest; three of the skill's seven reasons are never the answer. `./run.sh check task=order-migration` fails only on the expected "exactly 001.json ... 005.json" line
- **Suggested decision: technical** — move from new to technical: the verifier is sound and computed from each case's own database, but migrating an order database into a vendor schema is a developer's job; the cases are small and easy, and their prompts hint the trap.
