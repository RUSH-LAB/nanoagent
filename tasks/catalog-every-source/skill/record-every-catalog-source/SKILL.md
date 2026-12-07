---
name: record-every-catalog-source
description: List every current data source in a data portal's catalog export that matches what someone asks for, with how each is accessed, and count them.
---

# Listing the catalog sources that match a request

Someone gives you an export of a data portal's catalog (the portal's JSON or CSV download) and says which sources they want. You list every source that matches, with its access method, and count them.

## The catalog

Each listing has an `id` (such as `src-007`), a `name`, a `domain` (climate, health, finance, transport, education, energy), a `format` (csv, json, parquet, xml), an `access_method` (rest, file, hub, sql), a `license` (cc-by, cc0, odbl, proprietary), the year it was last `updated`, and `superseded_by`.

**Outdated listings.** A listing whose `superseded_by` holds an id is outdated: that id's listing replaces it. An outdated listing is never listed, even when it matches every condition and even when its own `updated` year looks recent. Its replacement is judged on its own fields like any other listing: it may match or not, whatever the outdated one did. A listing with an empty `superseded_by` (null in JSON, blank in CSV) is current.

## Matching

Read the request as conditions on these fields. A current listing matches when it meets every condition:

- each field the request restricts (domains, formats, access methods, licenses) holds one of the values allowed; a field the request says nothing about, or leaves open ("whatever the subject"), allows every value; "anything but X" allows every value except X;
- "updated in Y or later", "since Y" and "nothing older than Y" keep listings whose `updated` year is Y or later: Y itself is kept.

Check every listing in the export; never stop early.

## Your reply

Say briefly how you read the request, then end the reply with the answer between `<answer>` and `</answer>`, each on a line of its own: one line per matching current source, in the order the export lists them, holding its id, a space and its access method exactly as the export writes them, then a last line `Total: ` and the number of sources listed. When nothing matches, the answer is only `Total: 0`. For example:

```
<answer>
src-004 rest
src-017 sql
Total: 2
</answer>
```
