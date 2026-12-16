# [ ] zl166-protocol-trace-repairer

**Decision: Drop. Developer-only work (debugging a record's history against the team's own state machine, given as an XState config from their code), solved by brute force (try every single delete, insert or swap and replay), and the smallest edit that passes the check need not be what actually happened**

Author: Ziwen Liu (ZiwenLiu2002)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: validation, state machines

Skill summary: A business record (an order, a support ticket, a parcel) may only move through its steps in an allowed order, such as created, then paid, then shipped, then delivered; when one record's history is rejected by the company's check, it finds the single event to add, remove or swap that makes the history valid, or says none is needed or no single change works; for example, order 5521 went paid then delivered, which skips a step, so the fix is to add "ship" between them, and the order then ends delivered

Background (non-technical general description): Many business processes, such as an order, support ticket or shipment, move through a fixed set of stages, and software describes this with a state machine that lists which events are allowed in which stage. When a record's history breaks those rules, an engineer needs to find what went wrong and how to fix it. The task asks for the smallest single fix to such a history

## [ ] Task prompt

- Example: Our order checker rejected order 5521 and I can't see why. Orders start as created. From created, pay moves it to paid and cancel to cancelled. From paid, ship moves it to shipped and refund to cancelled. From shipped, deliver moves it to delivered. An order is finished when it's delivered or cancelled. Order 5521's events were pay, then deliver. What's the one change that would make it valid?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It reads the team's own XState machine file and events export, and follows its own rules for choosing one fix among several
    - Why bundle: Anyone with a state machine and an event history can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any state machine and any record's history
- Reasonable: No
  - Reason: Developer debugging solved by brute force
- Why this specific skill: Several single changes can fix a history, and only the skill's tie-break (earliest position, delete before insert before replace, then name) says which one to report
- Could other common skills do it: No
  - Reason: A general skill could replay the machine but would not know which fix to report when more than one works, so its answer could differ

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the fix, position, event and end state. The expected answer is computed by repair_trace (repair.py) from the machine in the prompt or the attached XState file and the history in the prompt or the export sorted by occurred_at. The tie-break and the lines are in the skill
- Too vague, what it would miss: Not too vague; the fix kind, position, event and end state are compared exactly, so another valid fix is rejected, as the skill requires
- Corner cases: The export is sorted by occurred_at as text, which is right for the equal-form UTC times here. Case 004 (already valid) and case 005 (no single fix) need Fix: none and the single not-possible line

Feedback from human on verifiers:

TBA
