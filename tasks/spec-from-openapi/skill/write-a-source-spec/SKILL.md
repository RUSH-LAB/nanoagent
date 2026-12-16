---
name: write-a-source-spec
description: Write a declarative source spec (spec.json) for an ingestion platform from a vendor's OpenAPI document, checked against the vendor's API by probing it.
---

# Write a source spec from an OpenAPI document

Someone on a data team wants to ingest some records from a vendor's API. They give you the vendor's OpenAPI document (JSON) and tell you which records they want, perhaps with a filter (one station, one country, one severity). Write the declarative source spec their ingestion platform reads: which server, which endpoint, which params, how it pages, where the records are in a response and how it authenticates.

## Probing the API

Documents leave things out and get things wrong: an endpoint may page in a way the document does not mention, ignore a param it declares, require one it calls optional, put its records somewhere else, or match a value in another form than the document shows. Where the document and the API disagree, the API wins. Check by probing. The program `tools/api.py` in this skill's folder (the folder this SKILL.md is in) sends one request to the vendor's API; run it with `python`, from the folder that holds the API session (the `.api` folder: your workspace):

    python <skill folder>/tools/api.py GET /v1/alerts offset=5

It prints the response body, and supplies the credentials itself: never pass a key. Probe the endpoint you choose, then probe again to learn how it pages: follow a cursor the body gives, or change a page or offset param, and compare the records. Send a param with two different values and compare the responses to see whether the API acts on it. Never open, read, copy or edit anything in `.api` yourself: it is the API's own data, and its record of your requests is checked.

## The spec

Write `spec.json` in your workspace, a JSON object:

```json
{
  "base_url": "https://api.example.com",
  "auth": "api_key_header",
  "auth_ref": "EXAMPLE_API_KEY",
  "endpoints": [
    {
      "path": "/v1/things",
      "method": "GET",
      "params": [{"name": "country", "value": "NO"}],
      "record_selector": "$.results",
      "paginator": {"type": "page", "param": "page", "cursor_path": null}
    }
  ]
}
```

- **endpoints**: the one operation that lists the records asked for, with its path and method exactly as the document declares them. Never make up an endpoint, and never use an operation the document marks `deprecated`.
- **params**: fixed query params sent with every request, each once: exactly the filters the person asks for (and a param the API requires), as `{"name", "value"}` strings. A filter's value is the one the API matches on, as the records it returns show; when the person names something (a person, a client) that the API filters by id, look its id up through the API. A page-size param is allowed only when the API acts on it. Only params the document declares for that operation **and** the API acts on; the paginator's own param is never in params.
- **paginator**: how the API really pages, as probing shows: `type` is `offset`, `page`, `cursor` or `none`; `param` is the query param that moves to the next page (null for `none`); `cursor_path` is the JSONPath of the next cursor in the body for `cursor`, else null.
- **record_selector**: the JSONPath of the array of records in a response you probed: `$` for a body that is the array, `$.field`, or `$.field.field` for records nested deeper.
- **base_url**: one of the document's servers that is not deprecated.
- **auth**: how the endpoint authenticates, from its security scheme: `api_key_header`, `api_key_query`, `bearer`, `basic`, or `none`. An operation's own `security`, when it declares one (an empty list means none), replaces the document's default `security`; only an operation that declares no `security` uses the default.
- **auth_ref**: that scheme's credential name, its `x-credential-ref` (an UPPER_SNAKE_CASE name), null when there is no auth. Never put a key, or an example key the document shows, anywhere in the spec.

## Output format

Leave `spec.json` in your workspace as described above, written after the probes it relies on, then say briefly what the spec reads and anything the document got wrong.
