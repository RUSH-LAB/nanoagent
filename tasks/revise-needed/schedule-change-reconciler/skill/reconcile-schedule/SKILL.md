---
name: reconcile-schedule
description: Apply a conference's posted schedule changes, in order, to the original session export, and report the final sessions in UTC, the cancellations and the room or speaker clashes left.
---

# Reconcile a conference schedule

The conference tool's export, `schedule.csv`, has one row per session: `Session` (its id), `Title`, `Room`, `Speakers` (speaker handles separated by spaces, possibly none), `Start` and `End`, each written `YYYY-MM-DDTHH:MM:SS` with `Z` or a UTC offset such as `+05:30`. The organizers' change log, `changes.csv`, has `Message` (its id) and `Change`, in the order the changes were posted.

## Applying the changes

Apply every change in the order of the log's rows, never sorted by message id. Ids are case-sensitive. Each change is one of:

- `Cancel S04.`: the session is cancelled, but keeps all its details.
- `Reinstate S04.`: the session is active again, with the details it has now, including every change made to it while it was cancelled.
- `Move S04 to room Elm.`: only its room changes.
- `Swap rooms of S04 and S07.`: the two sessions exchange rooms; nothing else changes.
- `Reschedule S04 to <start> through <end>.`: its start and end are replaced; nothing else changes.

A change starting with `Correction: ` is applied in its place in the log exactly as if the prefix were not there. A cancelled session can still be moved, swapped or rescheduled. Nothing changes a title or a speaker list.

## Times

Convert every time to UTC by its own offset (`10:30:00-05:00` is `15:30:00Z`), never guessing a time zone or daylight saving. Compare and report times in UTC, written `YYYY-MM-DDTHH:MM:SSZ`.

## Clashes

Only active sessions clash. Two active sessions clash when their times overlap (the later start is strictly before the earlier end, so a session ending at 15:00 and one starting at 15:00 do not overlap) **and** they are in the same room or share at least one speaker. The overlap runs from the later start to the earlier end.

## Output format

End your reply with `<answer>`, the lines below, then `</answer>`, each on a line of its own. First one line per active session, in order of session id:

`Session S01: room Atlas, speakers aruiz cliang, 2027-05-13T14:00:00Z to 2027-05-13T15:00:00Z`

with the speakers in alphabetical order separated by spaces, or `none`. Then one line per cancelled session, in order of id: `Cancelled: S04`. Then one line per clashing pair, in order of the pair's ids (the smaller id first):

`Conflict: S02 and S07, room Birch, speakers none, 2027-05-13T16:30:00Z to 2027-05-13T17:00:00Z`

giving the shared room or `none`, the shared speakers in alphabetical order or `none`, and the overlap in UTC. Leave out a section with nothing in it.
