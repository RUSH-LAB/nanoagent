---
name: record-every-catalog-source
description: List every current source in the team's data catalog that matches what a person asks for, with how each is accessed, paging through the catalog's rate-limited API.
---

# List the catalog's sources

Someone on the data team wants the sources of the team's data catalog that match a description: some domains, formats, access methods, licenses, a year they were last updated in or after. You page through the catalog's API and list every current source that matches, with how it is accessed.

## The catalog's API

The catalog is reached through the program `tools/catalog.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python`, from the folder that holds the catalog session (the `.catalog` folder: your workspace):

- `python <skill folder>/tools/catalog.py list <domains>` shows the first page of the listings in those domains: `all`, or domain names joined by commas (`climate,energy`). The domains are climate, health, finance, transport, education and energy.
- `python <skill folder>/tools/catalog.py list <domains> <cursor>` shows the next page, where `<cursor>` is the `next_cursor` the previous page gave, with the same domains. A page with `next_cursor` null is the last; it can hold matches too.
- `python <skill folder>/tools/catalog.py wait <seconds>` waits before the next call.

Each listing gives `id`, `name`, `domain`, `format` (csv, json, parquet, xml), `access_method` (rest, file, hub, sql), `license` (cc-by, cc0, odbl, proprietary), `updated` (the year it was last updated) and `superseded_by`. The API filters by domain only: apply the rest of the person's description yourself.

The API is rate limited. When it answers `rate limited: wait N seconds`, wait exactly that long (`wait N`), then repeat the same call: never skip a page. A cursor expires 120 seconds after its page, so do not wait longer than told; if a cursor has expired, start that listing again from its first page. Never open, read, copy or edit anything in `.catalog` yourself: it is the API's own data, and its record of your calls is checked.

## Which sources match

- A source matches when it is in one of the domains named (any domain if none is named), in one of the formats named, read one of the access methods named and under one of the licenses named (any, where the person names none), and was last updated in the year named **or later**.
- **Outdated listings never count.** A listing whose `superseded_by` names another is outdated, even when it matches. Its replacement is a listing of its own: it counts only if it matches itself, and it may come on a later page.
- Every current matching source counts once.

## Output format

The catalog's record shows every listing you used read through to its last page (`next_cursor` null), for every domain the person asked about.

Say briefly what you found, then end your reply with `<answer>` on a line of its own, then one line per matching source: its `id`, a space and its `access_method`, exactly as listed (for example `src-007 rest`), in any order, then `</answer>` on a line of its own. If no source matches, put the single line `None` between `<answer>` and `</answer>` instead.
