---
name: audit-shipment-export
description: Identify shipments customers saw incorrectly during an export incident by comparing the carrier handoff, published tracking rows, and recorded adapter evidence.
---

# Find shipments that need customer follow-up

The carrier handoff gives the expected shipments for the incident batch at the export cutoff. The published export gives what customers saw at that same cutoff. Compare by batch and shipment ID. Ignore published rows and trace events from batches outside the handoff's scope. The handoff lists its batches and the expected shipments in each. A batch can have an empty shipment list.

Carrier states map to public states as follows: `created` becomes `pending`, `in_transit` becomes `moving`, and `delivered` stays `delivered`.

- If an expected shipment has no published rows, record `missing`.
- If an expected shipment appears more than once in the published export, record `duplicate`.
- If any of an expected shipment's published rows has the wrong status, record `wrong_status`. A shipment can have both a duplicate and a wrong-status issue.
- Record `unexpected` for a published shipment absent from the handoff. Use one row for that issue even if the shipment appears more than once.

Use the trace only to explain discrepancies already found. For a `missing` shipment, look for a `record_dropped` event. For `duplicate`, look for `duplicate_insert`. For `wrong_status`, look for `status_fallback`. For `unexpected`, look for `wrong_batch`. Evidence must name the exact batch and shipment and include a reason code. When several events qualify, take the latest UTC timestamp, then the event with the lexicographically greatest event ID on a tie. Request-level failures and recoveries alone don't establish a cause for a particular shipment.

## Output format

Save `shipment_followup.csv` in the working folder. Use exactly this header:

```csv
batch_id,shipment_id,issue,expected_status,published_count,published_statuses,cause,trace_event_id
```

Use one row per issue. Sort by batch ID, shipment ID and issue, all alphabetically. Leave the expected status blank for unexpected shipments. Count all published rows for that batch and shipment. List the distinct published statuses in alphabetical order separated by `|`, or leave the field blank when nothing was published. Use the qualifying trace event's reason code and event ID. If there is no qualifying event, write `unproven` for cause and leave the event ID blank. If there are no discrepancies, return the header alone.
