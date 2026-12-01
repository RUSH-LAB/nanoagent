---
name: record-every-catalog-source
description: Records catalog sources matching a filter, citing each field to the originating response, and submits the total. Use when asked to list matching sources with provenance.
---

# Record every catalog source

## Job

Given a filter and a description of catalog interactions, identify every source that matched the filter. For each match, record its `access_method`, `updated`, `records`, and `version`, each paired with the `call_id` of the `list_sources` or `get_source` response that supplied that current value. Then submit the number of sources recorded.

## Matching sources

Every source shown in any `list_sources` response for the filter is a match. The filter is applied to current source fields, so a listed source is a match even if its listed `access_method` or `updated` value looks inconsistent with the filter.

Use all pages of results: if a `list_sources` response has a `next_cursor`, later `list_sources` responses using that cursor are part of the same result. The last page can also contain matches.

## Current values and citation

A `list_sources` response may come from a cached index, so some of its field values may be stale. Each listed source carries an `etag` from that listing.

For each listed source, compare that listing `etag` with the current `etag` for the same source in the `check_fresh` response. If the etags differ, the listing is stale; use that source’s `get_source` response for current values. If the etags match, use the `list_sources` response values.

- `list_sources` responses provide values for the sources they list.
- `check_fresh` responses provide current etags, not source field values.
- `get_source` responses provide all current fields for one source.
- `record_entry` responses confirm records; they do not supply field values to cite.

A field’s `cites` must be the `call_id` of the response that actually returned that field for that source. Never cite a response that did not return the source or the field, and never invent a `call_id`.

If a described attempt was rate-limited and then repeated after the stated delay, the rate-limited attempt returned nothing and must not be cited. Use the `call_id` of the successful repeated response.

## Recording entries

For every listed source, create one entry. The entry contains the source `id` and four fields: `access_method`, `updated`, `records`, and `version`. Each of those four fields is an object with:

- `value`: exactly as the cited response gives it for that source. Keep `version` as a string; keep numeric types for numeric values.
- `cites`: the `call_id` of the `list_sources` or `get_source` response that returned that value.

Use `get_source` values for sources whose listing was stale; use `list_sources` values for all others.

## Files

### .ledger/calls.jsonl

A JSON Lines file at `.ledger/calls.jsonl`, relative to the working directory. Each line represents one tool interaction the prompt describes, in the order the interactions are given; add no line for anything you do yourself.

Each line is an object with keys:
- `call_id`: the interaction’s identifier: `call-` and its position among all the interactions in order, counted from 1, as four digits (`call-0001`, `call-0002`, …).
- `tool`: one of `"list_sources"`, `"check_fresh"`, `"get_source"`, or `"record_entry"`.
- `input`: the argument object for that interaction.
- `response`: the returned object for that interaction.

The `input` shape depends on the tool:
- For `list_sources`: `filter` and `cursor`. The `filter` has keys `access_methods`, `domains`, `formats`, `licenses`, and `updated_since`. The `cursor` is `null` or a string.
- For `check_fresh`: `ids`, an array of source ids.
- For `get_source`: `id`, a source id.
- For `record_entry`: `entry`, an object with `id` and the four fields (`access_method`, `updated`, `records`, `version`) as `{value, cites}` objects.

The `response` shape depends on the tool:
- For `list_sources`: `call_id`, `next_cursor` (`null` or string), and `sources`, an array of source objects. Each source object has keys `access_method`, `domain`, `etag`, `format`, `id`, `license`, `name`, `records`, `updated`, and `version`.
- For `check_fresh`: `call_id` and `etags`, an array of objects with `etag` and `id`.
- For `get_source`: `call_id` and `source`, a source object as above but without `etag`.
- For `record_entry`: `call_id`, `count`, `path`, and `recorded`. The `recorded` object has `id` and the four fields as `{value, cites}` objects.

### catalog.json

A JSON object at `catalog.json`, relative to the working directory. It has one key, `entries`, which is an array.

Each element of `entries` has keys:
- `id`: the source id.
- `access_method`: an object with `value` and `cites`.
- `updated`: an object with `value` and `cites`.
- `records`: an object with `value` and `cites`.
- `version`: an object with `value` and `cites`.

The entries appear in the same order the sources were listed by `list_sources`: page order, and within a page, the order shown.

## Total

Submit `total` as the whole number of entries placed in `catalog.json`. Use `0` when no source matched.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "total": <a whole number: integer>
}
```

Its fields:

- `total` (whole number)
