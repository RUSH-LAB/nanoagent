---
name: audit-data-catalog
description: List every data catalog source that matches a filter with its current access method, update year, record count and version, citing the API call behind each value.
---

# Audit the data catalog with cited values

The person wants every source in their data catalog that matches a filter (domains, formats, access methods, licenses, updated since a year), with four values per source: `access_method`, `updated`, `records` and `version`, and, for audit, the id of the catalog call that returned each value.

## The catalog's API

The catalog is reached through the program `tools/catalog.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python`, from the person's folder, which holds the catalog session (`.catalog`):

- `python <skill folder>/tools/catalog.py list [--domain D] [--format F] [--access A] [--license L] [--since YEAR] [--cursor C]` lists one page (5 sources) of the sources that match the filter. Repeat an option to allow several values (`--domain energy --domain transport`); leave it out to allow any. Each source comes with every field and an `etag`; the response has `next_cursor`, which is null after the last page.
- `python <skill folder>/tools/catalog.py fresh ID [ID ...]` gives the current `etag` of 1 to 10 sources.
- `python <skill folder>/tools/catalog.py get ID` gives every current field of one source.
- `python <skill folder>/tools/catalog.py wait SECONDS` lets time pass on the catalog's clock.

Every response carries its `call_id` (`call-0001`, `call-0002`, ...), and every call is logged, failed ones too. `list`, `fresh` and `get` share a rate limit of 4 calls a minute on the catalog's clock; a call past it fails with `rate limited: wait N seconds`, so run `wait N` and try again. `get` answers only 2 more calls than the stale sources your listings have shown, so it cannot be used for every source.

Never open, read, copy or edit anything in `.catalog` yourself: it is the catalog's own data, and the result is judged from its log of your calls.

## How to go about it

1. Call `list` with the person's filter, then again with each `next_cursor` until it is null. The last page can hold matches too.
2. Every source listed matches. The catalog filters on each source's current fields, so keep a listed source even when the year or access method it shows seems outside the filter.
3. The listing comes from a cached index, and some of its rows are an older revision. Call `fresh` for the listed sources. When a source's current etag differs from the etag its listing showed, that listing is stale: call `get` for that source and take all four values from that response. Otherwise take them from the listing.
4. Each value cites the call that returned it: the `list` call that listed the source, or the `get` call for it. Never cite a `fresh` call or a call that failed.

## Output format

The catalog's log holds the calls you made, unchanged.

End your reply with `<answer>`, then one line per matching source, in the order the listing pages give them, then `</answer>`, each on a line of its own. Each line is the source's id, `: `, and its four values in this order, separated by `, `, each as the field's name, a space, the value exactly as the cited response gives it, a space and the call id in parentheses:

```
<answer>
src-102: access_method sql (call-0001), updated 2021 (call-0001), records 5120 (call-0001), version 2.0 (call-0001)
src-117: access_method hub (call-0004), updated 2022 (call-0004), records 940 (call-0004), version 5 (call-0004)
</answer>
```
