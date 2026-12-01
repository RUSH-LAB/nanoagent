---
name: write-a-source-spec
description: Writes a declarative source spec that reads goal records from an OpenAPI service after probing it. Use when asked to generate spec.json for an API.
---

# Write a source spec

## Job

Write a declarative source spec that reads the goal's records from the task's API into the source spec file, then submit that file's path. The goal's records are described in plain English in the task message; identify the endpoint that serves them.

## Read the document

Use read_openapi with the task's OpenAPI document. Use only operations it declares, with their path and method exactly as declared; never invent an endpoint. For each operation, note its declared query parameters, its security, and the document's servers.

## Probe before writing

Before writing the spec, use probe to call the goal's endpoint. Probe again to learn how it pages: the document may leave out paging, and the API may ignore a parameter the document declares. Follow a next cursor or change a page or offset parameter and compare the responses, so you know what the paginator must do.

For the goal's observations (station ST-002), confirm the response contains an array of records and a next-cursor value, and confirm whether any declared optional parameters are ignored.

## Base URL and authentication

- `base_url`: use one of the document's servers that is not deprecated, exactly as declared.
- `auth`: set to the kind of the operation's security scheme (for example `api_key_header`, `api_key_query`, or `bearer`). If the operation declares its own security, it replaces the document's default security; an operation with no declared security uses the default. A declared empty security means no authentication.
- `auth_ref`: use the credential NAME for that scheme, never a key and never any example key shown in the document.

## Endpoint entry

For each endpoint that reads the goal's records:

- `path` and `method` exactly as declared.
- `params`: list only fixed query parameters the document declares for that operation and the API actually acts on. Send required ones. Optional parameters are included only if the goal needs them or the API requires them in practice. Do not put the paginator's own parameter here.
- `record_selector`: a JSONPath to the array of records in a probed response. Use `$` for a root array, `$.field` for a field, or `$.field.field` for records nested deeper.
- `paginator`: choose the type that matches how the API pages. The type is one of `offset`, `page`, `cursor`, or `none`. For cursor paging, set `param` to the cursor query parameter's name and `cursor_path` to the JSONPath of the next cursor in the body; for non-cursor paging, `cursor_path` is null.

For the goal's observations, use the station identifier ST-002 in the required station parameter. Pagination is cursor-based: `paginator.type` is `cursor`, `paginator.param` is the cursor parameter name, and `paginator.cursor_path` selects the next-cursor value in the response.

## Source spec file

Write the source spec at the workspace root as `spec.json`. It must have exactly these top-level keys: `base_url`, `auth`, `auth_ref`, `endpoints`. Each endpoint object has exactly `path`, `method`, `params`, `record_selector`, and `paginator`. `params` is an array of `{name, value}`. `paginator` is an object with `type`, `param`, and `cursor_path`.

The workspace's ledger file `.ledger/calls.jsonl` is already populated with the document read and probe calls; leave it as is.

## Submission

Submit the path `spec.json`. The submitted output path is that file path.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>"
}
```

Its fields:

- `path` (text)
