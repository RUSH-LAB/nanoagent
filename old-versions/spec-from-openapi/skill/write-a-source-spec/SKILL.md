---
name: write-a-source-spec
description: Creates a source spec file that reads goal records from an OpenAPI-described API using its declared operations and probed responses. Use it when asked to produce a source spec.
---

# Write a source spec

## Job
Write a source spec in `spec.json` for fetching the goal records from the task's API, using the OpenAPI document and the supplied probe responses supplied in the task message. Then submit the path `spec.json`.

## Ground rules
- Use only operations the OpenAPI document declares, with their paths and methods exactly as declared. Never invent an endpoint.
- The probe responses show what the API actually returns and how it pages. An API may ignore a query parameter the document declares; trust the probe responses.
- Choose a server from the document that is not deprecated, preferring the first such server in the document's order.

## `spec.json` shape
`spec.json` is a JSON document with exactly these keys: `base_url`, `auth`, `auth_ref`, `endpoints`.

- `base_url`: the chosen non-deprecated server URL.
- `auth`: the kind of the first security scheme that applies to the goal operation: an apiKey scheme sent in a request header is `api_key_header`, an apiKey scheme sent as a query parameter is `api_key_query`, an http scheme with the bearer scheme is `bearer`, and one with the basic scheme is `basic`; `none` when no scheme applies.
- `auth_ref`: the name of the credential that scheme's description says hosts keep its key in (`null` when `auth` is `none`). It is a name, never an actual key and never an example key shown in the document.
- `endpoints`: a list with one endpoint entry for the goal records.

If the goal operation declares its own security, that declaration applies; an empty security declaration means no authentication. If the operation does not declare its own security, use the document's default security.

## Endpoint entry
Each endpoint entry has exactly these keys: `path`, `method`, `params`, `record_selector`, `paginator`.

- `path` and `method`: the goal operation's path and HTTP method exactly as declared.
- `params`: a list of fixed query parameters to send on every request, each `{"name": ..., "value": <text>}`. List exactly the query parameters the operation declares as required, each with the value the task gives for it, in the document's order; add no optional parameter. If none is required, use `[]`. Do not put the paginator's own query parameter here.
- `record_selector`: a JSONPath to the array of goal records in the probed response body. If the response body itself is the array, use `$`. If the array is under a property, use `$.property`. If it is nested deeper, use `$.property.property`. Never append `[*]`.
- `paginator`: a JSON document with exactly these keys: `type`, `param`, `cursor_path`.

## Paginator
- `type` is one of `offset`, `page`, `cursor`, or `none`.
- `param` is the name of the query parameter that controls paging; for `none`, it is `null`.
- `cursor_path` is a JSONPath to the next cursor in the response body when `type` is `cursor`; otherwise it is `null`.

Determine pagination by comparing the probe responses:
- If a probe response contains a next cursor and following it changes the returned records, use `cursor`.
- Otherwise, if changing the offset query parameter changes the returned records, use `offset` with that parameter.
- Otherwise, if changing the page query parameter changes the returned records, use `page` with that parameter.
- Otherwise, use `none`.

## Ledger file
Leave `.ledger/calls.jsonl` unchanged. It is line-delimited JSON, one line per recorded call.

Each line has exactly these keys: `tool`, `call_id`, `input`, `response`.

- `tool` is `probe`.
- `call_id` identifies the call.
- `input` has exactly these keys: `document`, `method`, `params`, `path`. Its `params` is a list of entries, each with exactly `name` and `value`.
- `response` has exactly the key `body`, whose value is a string containing the response body.

## Final step
Write the complete spec to `spec.json`, replacing any previous contents, then submit the path `spec.json`.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"
}
```

Its fields:

- `path` (text)
