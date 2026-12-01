---
name: connect-to-each-of
description: Checks each source's reachability via credential references, reports all records from each reachable source, and names the credential to access each blocked one. Use for connectivity audits.
---

# Connect to each of

## Goal and scope

You are given a set of data sources that are part of the task, along with information about credential references and connection attempts. Your job is to determine which sources are reachable and which are blocked, and for reachable ones, to count their records and identify missing required fields. For blocked ones, name the exact credential reference that would unblock them.

## Getting started

You will receive a list of all credential references, each marked as set or unset, and the sources each reference is listed for. Only the sources explicitly named in the task belong in your report; ignore any other sources that appear in the reference lists.

For each task source, there will be a record of connection attempts using the references listed for it. These attempts indicate whether a connection was opened, or why it failed. A reference may be accepted by the source, or it may be rejected as revoked (even though a key is set) or retired (the source no longer accepts it). Usually each source has exactly one reference it accepts; if that reference is set, the source is reachable; if it is unset, the source is blocked.

## Determining reachability

- For each task source, examine the connection attempts for its listed references.
- Identify which reference, if any, the source accepts. The data will tell you this.
- If the accepted reference has a key set (i.e., it is not marked as unset), the source is reachable. Proceed to count its records.
- If the accepted reference is unset, the source is blocked. Record the exact name of that reference as the unblock credential.
- If no reference is accepted (all are revoked or retired), the source is still blocked, but there may be no unblock credential. In such cases, treat it as blocked and leave the credential blank? Actually the task says "name the credential that unblocks every one that is not reachable". The case background says each source accepts exactly one ref, so we can assume that there is always an accepted ref. But to be safe, we can say: if no accepted ref exists, note that the source is blocked but cannot be unblocked by any listed reference; however, for this task, such a case should not occur.
- A "temporarily unavailable" connection attempt does not indicate a block; it means the attempt was retried and eventually succeeded. Treat the source as reachable if any attempt succeeds.

## Counting records for reachable sources

For each reachable source, you will be given pages of records. Process as follows:

- Start with the first page. Each page may include a "next cursor" that points to the next page; continue until there is no next page.
- If a page retrieval is marked as "temporarily unavailable", retry it with the same cursor until it succeeds. Do not skip it.
- A source may have zero records: its only page will be empty.
- Each record has a unique identifier. Count each identifier once, even if the same record appears on multiple pages.
- The data also tells you which fields are required for that source. For each required field, count how many distinct records (after deduplication) lack that field. A record lacks a field if it does not contain it at all, if it holds null, or if it holds an empty string. Optional fields are never counted, regardless of how often they are missing.

- Record the total number of unique records and, for each required field that is missing in at least one record, the count of records missing it.

## Reporting

For each task source, you must include it exactly once, either as reachable or as blocked. In your final answer:

- For each reachable source, provide its identifier, the record count, and a list of missing required fields with their counts (empty if none).
- For each blocked source, provide its identifier and the exact name of the credential reference that would unblock it.
- Add a short summary sentence describing the overall outcome.

Never include actual key values or sensitive information. Only reference the names of credential references.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "reachable": [
    {
      "source_id": "<the id of a source a connection was opened to>",
      "record_count": <a whole number: how many records it holds, over every page, each id once>,
      "missing_fields": [
        {
          "field": "<a required field some records lack>",
          "records": <a whole number: how many of the source's records lack it (1 or more)>
        }
      ]
    }
  ],
  "blocked": [
    {
      "source_id": "<the id of a source no connection could be opened to>",
      "unblock_credential": "<the exact credential ref NAME a person must set to unblock it>"
    }
  ]
}
```

Its fields:

- `reachable` (list): Every task source a connection was opened to, each once
  - `source_id` (text): The id of a source a connection was opened to
  - `record_count` (whole number): How many records it holds, over every page, each id once
  - `missing_fields` (list): Each of its required fields that at least one of its records lacks, with how many lack it; empty when none do
    - `field` (text): A required field some records lack
    - `records` (whole number): How many of the source's records lack it (1 or more)
- `blocked` (list): Every task source no connection could be opened to, each once
  - `source_id` (text): The id of a source no connection could be opened to
  - `unblock_credential` (text): The exact credential ref NAME a person must set to unblock it

List `reachable` sorted by `source_id`, A to Z (plain character order, as Python's sorted() gives).

List `blocked` sorted by `source_id`, A to Z (plain character order, as Python's sorted() gives).
