---
name: repair-protocol-trace
description: Repairs a protocol trace by deleting, inserting, or replacing one event to make it accepted by a given state machine. Use it when asked to fix a missing, extra, or wrong event.
---

# Repair protocol trace

## Goal

You are given a deterministic finite‑state machine description and a sequence of events (the trace). Your job is to find the minimal one‑edit repair that makes the trace accepted by the machine, or to report that no such repair exists.

## Input you receive

- The initial state of the machine.
- A set of accepting states.
- A list of transitions: each transition gives a source state, an event name, and a target state. No two transitions share the same source and event, so at most one target exists for any (source, event) pair.
- A sequence of events (the trace) to be replayed.

## How replay works

1. Start in the initial state.
2. For each event in the trace, in order:
   - Look for a transition whose source is the current state and whose event matches the current event.
   - If such a transition exists, move to its target state.
   - If not, replay is rejected.
3. When all events are consumed, the trace is accepted if the final state is one of the accepting states.

## Original trace is already accepted

If the trace replays without error and ends in an accepting state, the canonical repair is:

- kind: `none`
- index: `-1`
- event: empty
- repaired_trace: the original trace
- final_state: the state yielded by replaying the original trace

## One‑edit repairs

If the original trace is not accepted, consider every possible single edit:

- **Delete**: remove the event at zero‑based index `i` (for every valid `i` from 0 to length‑1 of the original trace).
- **Insert**: add an event at position `i` (for every `i` from 0 through the length of the original trace, inclusive, meaning before the first event or at the very end). The inserted event must be a name that appears as an event in at least one transition.
- **Replace**: change the event at index `i` to a different event (for every valid `i`). The replacement event must also be a name that appears in the transitions.

For each candidate edit, replay the edited trace. Keep only those edits that produce an accepted trace (i.e., consume all events and end in an accepting state).

## Choosing the best repair

Among all accepted one‑edit repairs, select the winner using these rules, in order:

1. **Lowest index** – the smallest zero‑based edit position.
2. **Edit kind** – if indices tie, prefer `delete`, then `insert`, then `replace`.
3. **Lexicographically smallest event** – for the winning kind and index, choose the smallest event name (standard string order).

If multiple edits meet all criteria, pick the one that is lexicographically smallest by event name.

## No repair exists

If no accepted one‑edit repair is found (and the original trace was not accepted), the result is:

- kind: `unrepairable`
- index: `-1`
- event: empty
- repaired_trace: empty
- final_state: empty

## Output

Report the chosen repair with:

- its kind (`none`, `delete`, `insert`, `replace`, or `unrepairable`)
- the edit index (zero‑based), or `-1` when not applicable
- the inserted or replacement event, empty otherwise
- the accepted repaired trace (the exact list of events with the edit applied), or empty for `unrepairable`
- the final state of the repaired trace, or empty for `unrepairable`

When the original trace is already accepted, the repaired trace is the original trace and the final state is the state resulting from replaying it.

## Additional notes

- All events in the trace are given as strings; comparisons for lexicographic order are case‑sensitive.
- Indices are zero‑based; an insertion can happen at position 0 (before the first event) or at the very end (one position beyond the last event).
- The original trace may be empty.
- Transitions are unique by (source, event), so no ambiguity exists when replaying.
- You may use any tools you like (e.g., a shell, Python) to compute the answer; no specific tools are assumed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "kind": "<one of none, delete, insert, replace, unrepairable>",
  "index": <a whole number: edited zero-based position; -1 for none or unrepairable>,
  "event": "<inserted or replacement event; empty otherwise>",
  "repaired_trace": [
    "<string>"
  ],
  "final_state": "<final accepting state, or empty when unrepairable>"
}
```

Its fields:

- `kind` (one of `none`, `delete`, `insert`, `replace`, `unrepairable`): Canonical repair kind or unrepairable
- `index` (whole number): Edited zero-based position; -1 for none or unrepairable
- `event` (text): Inserted or replacement event; empty otherwise
- `repaired_trace` (list): Accepted repaired trace, or empty when unrepairable
- `final_state` (text): Final accepting state, or empty when unrepairable

If the task cannot be done for the case you are given (for example, a transition names a state that was not declared), write `{"refused": "<why>"}` to `answer.json` instead.
