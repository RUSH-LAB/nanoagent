---
name: audit-retries
description: Finds which web-agent actions were retried after a failure and how many later attempts each got. Use it when asked to identify retried actions from a browsing log.
---

# Audit retries

## Task

Find every case where the same action on the same page was attempted again after an earlier attempt of that same action on that page had already failed. For each such case, count how many attempts came after that first failure.

## Input

You are given a chronological log of web-browsing events. Each event has:

- the page location the agent was on,
- the action the agent took,
- whether the action succeeded or failed.

You may use any tools you have, such as a shell or Python, to work out the answer.

## Normalize page locations

Before grouping events, convert each page location:

- lowercase the host and path,
- remove a trailing slash from the path,
- drop query parameters that are only session identifiers, timestamps, ad-tracking parameters, or referrers,
- sort the remaining query parameters alphabetically.

Use this normalized location as the page identity.

## Group events

Group all events with the same normalized page location and the same action together. Within each group, keep the success/failure results in the order they happened.

## Count retries

For each group:

1. Find the first failure.
2. If there is no first failure, the group has no retries.
3. Count the results after that first failure. That number is the retry count.
4. If the first failure is the last result in the group, the retry count is zero.

A group is reported only when its retry count is at least 1.

## Report

List each qualifying group once, with:

- the normalized page location,
- the action exactly as it appeared in the log,
- the retry count.

If no group qualifies, the result is empty.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "retries": [
    {
      "state": "<a canonical page state>",
      "action": "<the action taken, e.g. click:checkout>",
      "retry_count": <a whole number: how many times the pair was attempted after an earlier attempt of it failed>
    }
  ]
}
```

Its fields:

- `retries` (list): Every (state, action) pair attempted again after an earlier attempt of the same pair failed, with its count
  - `state` (text): A canonical page state
  - `action` (text): The action taken, e.g. click:checkout
  - `retry_count` (whole number): How many times the pair was attempted after an earlier attempt of it failed

List `retries` sorted by `state`, A to Z (plain character order, as Python's sorted() gives).
