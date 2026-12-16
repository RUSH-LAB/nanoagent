# [ ] shipment-export-audit

**Decision (suggested by AI): revise-needed. The rules are clear, the verifier computes every row from the case files, and the 10 cases test different rules. But each case is a 1-3 shipment batch with 1-3 trace events whose event names match the skill's vocabulary word for word. That makes the answer easy to spot by eye: the PR's Codex pilot got 10/10.**

Author: Jacob Lieb (jwlieb, jwl10)
Reviewer 1: AI (2026-12-16)
Reviewer 2: AI (2026-12-16)

Type: data reconciliation, logistics tracking incident

Difficulty: Easy
  - Reason: Each batch has 1-3 shipments and 1-3 trace events, so the discrepancies are visible at a glance. The traps are the batch scope, the latest event or greatest event ID on ties, decoy events and the carrier-to-public status mapping. PR's Codex pilot: 10/10 right, 4.8 tool calls on average

Skill summary: After a tracking-export incident, it lists the shipments customers saw wrongly (missing, duplicated, wrong status, or from another batch) and names each one's cause from the adapter's event trace

Background (non-technical general description): A carrier hands a shipping company a list of parcels and their states. An adapter copies that list into the tracking page customers see. When the copy goes wrong, some parcels vanish, show twice, show the wrong status, or appear under a batch they don't belong to. Support needs the list of parcels to follow up on, and engineering wants each one tied to the logged event that explains it. The exact rules are summarized in the skill

## [ ] Task prompt

- Example: Can you check the Denver export before Support opens tickets? Engineering mentioned a retry on an empty page, and I only need shipments that actually look wrong.
- Natural or too structured: Natural
  - Reason: The prompts read like a support lead's messages and don't name files or restate rules. Several hint at the answer, though ("pulled in a parcel from a different batch" in 006, "two different updates for one parcel" in 007). The attached files are tiny hand-made stand-ins (a 3-row CSV, a 2-line JSONL) rather than an export of realistic size

## [ ] Skills

- Tool bundle or custom: Custom
  - Reason:
    - Why custom: It encodes one adapter's event vocabulary (record_dropped, duplicate_insert, status_fallback, wrong_batch), its status mapping and its follow-up CSV
    - Why bundle: N/A
- Unique and specific to the task prompt: Yes
  - Reason: It applies only to this kind of export audit with these three input files
- Reasonable: Yes
  - Reason: N/A
- Why this specific skill: It fixes what counts as each issue, which trace event proves it, how to break ties and the exact CSV form
- Could other common skills do it: No
  - Reason: A general reconciliation skill would not know the event-to-issue mapping, the tie-break or the "unproven" rule

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: verifiers/audit.py recomputes the follow-up CSV from each case's handoff, export and events in use-cases/files/, and compares shipment_followup.csv row by row. Whitespace and a BOM are ignored, and the reason names the first wrong row. All the rules it applies are stated in the skill
- Too vague, what it would miss: Not too vague; every column of every row must match, including the event ID
- Corner cases: The skill doesn't say whether expected_status is the carrier state or the public state. The solver writes the public one (audit.py:56), so an agent writing `in_transit` fails. Timestamps are compared as strings (audit.py:51), which is right only because every case uses the same `...Z` format. If a batch listed the same shipment twice, the handoff dict would keep the last one silently, but no case does this

Feedback from human on verifiers:


## Updates from student PRs

### PR #67 (jwlieb, jwl10): Add five benchmark tasks for jwl10
- Merged: yes
- What changed: new task. Skill audit-shipment-export (find shipments customers saw wrongly during a tracking export incident by comparing the carrier handoff, the published tracking rows and the adapter's recorded events, and name the cause and trace event); env/ with no dependencies; 10 cases, each with adapter_events.jsonl, carrier_handoff.json and customer_tracking_export.csv; the answer is a saved shipment_followup.csv; solver verifiers/audit.py. Per the PR's Codex pilot: 4.8 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

- Use cases: 001-010 each test a different rule.
  - 001: clean batch (header only).
  - 002: missing.
  - 003: duplicate.
  - 004: wrong status, latest of two events.
  - 005: one proven and one unproven missing.
  - 006: cross-batch unexpected, out-of-scope row ignored.
  - 007: duplicate plus wrong status on one parcel.
  - 008: empty batch with two unexpected.
  - 009: same-timestamp tie broken by event ID, file out of order.
  - 010: decoy record_dropped on a wrong-status parcel gives unproven.

  The prompts are hand-written, not a template. The data is minimal hand-made filler: 1-5 export rows and 1-3 events per case.
- New problems:
  - The files are too small to need the skill's method, which explains the 10/10 pilot.
  - Each event name matches its issue word for word, so finding the trace event is a lookup.
  - expected_status (carrier vs public state) is unstated in SKILL.md.
  - `./run.sh check task=shipment-export-audit` fails only on the 10-case count, as expected.
- **Suggested decision: revise-needed.** Move from new to revise-needed. Each export should be realistic in size: many shipments across batches, with request-level noise in the trace, so the audit needs the skill's rules and can't be done by eye. The skill should also say that expected_status is the public state.
