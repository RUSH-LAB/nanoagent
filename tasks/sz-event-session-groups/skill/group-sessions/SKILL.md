---
name: group-sessions
description: Split each user's analytics events into sessions using an inactivity timeout, from an events export with one row per event.
---

# Group events into sessions

## Reading the export

Each row is one event: its id, the user, its time and what happened. Rows are in no particular order and users are mixed together, so sort before grouping. Use the full date and time: a session can run past midnight.

## The rule

1. Treat each user on their own.
2. Order that user's events by time, and events in the same minute by event id.
3. The first event starts a session. Each next event joins the current session when the time since the **previous event** (not since the session began) is at most the timeout; a gap exactly equal to the timeout still joins. A longer gap starts a new session.

## Output format

End your reply with an `<answer>` block holding one line per session, `<user>: <event id>, <event id>, ...` with the session's events in order, for every user. For example:

```
<answer>
u_10: ev100231, ev100245
u_10: ev100410
u_22: ev100236, ev100300, ev100302
</answer>
```
