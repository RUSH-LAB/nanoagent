# [ ] shipment-export-audit

Author:
Reviewer 1:
Reviewer 2:

Type:

Difficulty:
  - Reason:

Skill summary:

Background (non-technical general description):

## [ ] Task prompt

- Example:
- Natural or too structured:
  - Reason:

## [ ] Skills

- Tool bundle or custom:
  - Reason:
    - Why custom:
    - Why bundle:
- Unique and specific to the task prompt:
  - Reason:
- Reasonable:
  - Reason:
- Why this specific skill:
- Could other common skills do it:
  - Reason:

## [ ] Verifier

- [ ] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable:
  - Reason:
- Too vague, what it would miss:
- Corner cases:

Feedback from human on verifiers:


## Updates from student PRs

### PR #67 (jwlieb, jwl10): Add five benchmark tasks for jwl10
- Merged: yes
- What changed: new task. Skill audit-shipment-export (find shipments customers saw wrongly during a tracking export incident by comparing the carrier handoff, the published tracking rows and the adapter's recorded events, and name the cause and trace event); env/ with no dependencies; 10 cases, each with adapter_events.jsonl, carrier_handoff.json and customer_tracking_export.csv; the answer is a saved shipment_followup.csv; solver verifiers/audit.py. Per the PR's Codex pilot: 4.8 tool calls on average, 10/10 right.
- Review points it touches: every field is empty (new task).
- Your update:
