---
name: fix-deadlock
description: Read a lock-monitor snapshot, find any deadlock, and choose the sessions to kill that break every cycle while losing the least work.
---

# Breaking a deadlock

You get a snapshot of the sessions in a lock monitor, usually its CSV export: each session's id, the application and user it belongs to, the locks it holds (space-separated), the one lock it is waiting for (empty when it waits for nothing) and the rows it has modified. The person tells you which applications must never be killed.

## Who waits for whom

Locks are exclusive. A session waiting for a lock that another session holds waits for that session. A session waiting for a lock nobody holds waits for no one, and neither does a session that is not waiting. A session waiting for a lock it holds itself waits for itself.

A **deadlock** is a cycle of sessions, each waiting for the next and the last for the first (a session waiting for itself is a cycle of one). Since every session waits for at most one lock, cycles never share a session. Sessions that wait, directly or down a chain, for a session in a cycle are stuck behind it, but they are not part of the cycle: killing them breaks nothing. A long chain of waiting sessions that ends at a session that is not waiting is no deadlock, however slow it is.

## What to kill

- Killing a session rolls back its work (the rows it modified) and frees every lock it holds.
- Never kill a session of an application the person protects.
- Break every cycle while losing as few rows as possible: in each cycle, kill its unprotected session with the fewest rows modified; on a tie, the one whose id comes first in plain string order.
- If any cycle has only protected sessions, no plan breaks every deadlock: say so, and kill nothing. Never offer a partial fix as the answer.
- With no cycle at all, nothing needs killing.

## Output format

End your reply with `<answer>`, these four lines, and `</answer>`, each on a line of its own:

- `Status: deadlock` when there is a cycle and a plan breaks them all, `Status: stuck` when some cycle has only protected sessions, `Status: no deadlock` when there is no cycle;
- `Kill: ` and the sessions to kill, in plain string order, separated by `, `, or `Kill: none`;
- `Rows lost: ` and the rows modified by those sessions, added up (`0` when none are killed);
- `Locks freed: ` and every lock the killed sessions hold, in plain string order, separated by `, `, or `Locks freed: none`.

For example:

```
<answer>
Status: deadlock
Kill: 2207, 2219
Rows lost: 58
Locks freed: accounts:14, orders:3, orders:9
</answer>
```
