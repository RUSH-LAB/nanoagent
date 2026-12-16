---
name: repair-protocol-trace
description: Find the single change (delete, insert or replace one event) that makes a record's event history valid for its state machine, or say none is needed or possible.
---

# Repairing an event history against its state machine

Someone has a state machine (an order, ticket or shipment lifecycle) and one record's event history that their check rejects, and wants the one change that fixes it.

## The state machine

It comes described in words or as an XState machine config (JSON): `initial` names the start state, and `states` maps each state to its `on` map of event to target state (a target may be a string or an object with a `target`). A state with `"type": "final"` is an end state. Each state has at most one target per event. Event names are case-sensitive.

## The history

It comes in words or as an events export. From an export, take only the rows of the record asked about, ordered by their `occurred_at` time, not by their row order.

## Replaying

Start in the initial state and apply each event in turn: follow the state's transition for that event, and if it has none, the replay fails. The history is valid when every event applies and the last state is an end state.

## Choosing the fix

- If the history is already valid, nothing needs fixing.
- Otherwise try every single change: delete any one event; insert any event that the machine knows (that appears in some transition) at any position, before the first event, between two, or after the last; or replace any one event by a different event the machine knows. Keep the changes whose result is valid.
- From those, take the change at the earliest position. On a tie, prefer a delete, then an insert, then a replace. Then prefer the event name that sorts first in plain character order (uppercase before lowercase).
- If no single change works, say so; never suggest two changes.

The position counts events from 1: a deleted or replaced event's place in the history, or the place an inserted event takes in the fixed history (inserting before the first event is position 1).

## Output format

Explain briefly, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own:

- a fix: `Fix: delete`, `Fix: insert` or `Fix: replace`, then `Position: <n>`, then, for an insert or replace only, `Event: <event>`, then `Ends in: <the end state of the fixed history>`;
- nothing to fix: `Fix: none`, then `Ends in: <its end state>`;
- no single change works: `Fix: not possible with one change` alone.

For example:

```
<answer>
Fix: replace
Position: 3
Event: approve
Ends in: archived
</answer>
```
