---
name: disk-schedule
description: Work out the order a disk head serves pending requests under FCFS, SSTF or SCAN, the cylinders it passes through, and its total head movement.
---

# Disk scheduling: FCFS, SSTF and SCAN

The person gives a disk's number of cylinders (numbered from 0 to one less than that), where the head is, the pending requests in the order they arrived, and the policy or policies they want. All requests are waiting from the start. A request repeated in the queue is a separate request and is served, and listed, each time.

The head's **path** starts at its current cylinder and lists, in order, the cylinder of every request it serves, plus, for SCAN, the end of the disk where it turns round. The **head movement** is the sum of the distances between consecutive cylinders of the path.

## FCFS

Serve the requests in the order they arrived.

## SSTF

Repeatedly serve the pending request closest to where the head is now. When two are equally close, serve the one on the lower cylinder (and, for the same cylinder, the one that arrived first).

## SCAN

The head sweeps in its current direction. If the person does not say the direction outright but gives the previous request, the head is moving from that cylinder towards the current one.

1. Serve any request at the head's own cylinder first.
2. Serve every request ahead of the head in its direction, nearest first.
3. If requests remain behind it, the head carries on to the end of the disk (the last cylinder going up, cylinder 0 going down), which goes into the path, then turns round and serves the rest, nearest first.
4. Stop at the last request. If none remain behind it, the head does not go on to the end.

## Output format

Explain your working briefly, then end your reply with `<answer>`, then two lines for each policy asked about, in the order asked, then `</answer>`, each on a line of its own:

```
<answer>
SCAN path: 20, 15, 8, 0, 31, 46
SCAN head movement: 66
</answer>
```

The first line is the policy's name in capitals (`FCFS`, `SSTF` or `SCAN`), ` path: ` and the path's cylinders separated by `, `. The second is the name, ` head movement: ` and the total as a whole number.
