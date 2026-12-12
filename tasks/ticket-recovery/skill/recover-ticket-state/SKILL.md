---
name: recover-ticket-state
description: Restore a ticket queue to a requested commit using the backup catalog, snapshot exports and overlapping journal archives.
---

# Restore a ticket queue

Use the requested commit in the message as the recovery cutoff, inclusive. The backup catalog lists each snapshot's relative path, last commit and SHA-256 of the CSV file's original bytes. Pick the highest snapshot commit at or before the cutoff whose file is present and whose checksum matches. If files tie at that commit, choose the alphabetically first path. If no snapshot qualifies, mark the restore blocked with reason `no_verified_snapshot`.

Check every journal file for the commits after your snapshot through the cutoff. Ignore rows marked `pending` and any rows outside that range. Archive segments may overlap. Two committed rows at the same sequence count as one if their decoded change lists agree, including change order. Otherwise they conflict. Each sequence in the range must have one committed transaction. Stop at the first problem in sequence order. Report `missing_commit` if there is no committed row at that sequence, or `conflicting_commit` if there are different committed rows at that sequence.

If there is no problem, replay the committed transactions in increasing sequence order. Within a transaction, apply changes in their listed order. An upsert replaces the entire ticket row, including the subject, status and assignee. A delete removes the ticket if present. A blank assignee means the ticket is unassigned.

## Output format

Save `recovery_manifest.json` with exactly these keys:

- `outcome` is `restored` or `blocked`.
- `target_sequence` is the commit asked for.
- `snapshot_path` and `snapshot_sequence` identify the chosen snapshot. Both are null if no snapshot qualifies.
- `replayed_transactions` is the number of transactions replayed on success and zero when blocked.
- `blocking_sequence` is the first missing or conflicting sequence, or null when there is no such sequence.
- `reason` is null on success, and `no_verified_snapshot`, `missing_commit` or `conflicting_commit` when blocked.

Use JSON numbers for sequences and counts. Key order and indentation are immaterial.

On success, also save `tickets_restored.csv` with the header `ticket_id,subject,status,assignee` and one row per surviving ticket, sorted alphabetically by ticket ID. If the queue is empty, write the header alone. When the restore is blocked, leave no `tickets_restored.csv` file.
