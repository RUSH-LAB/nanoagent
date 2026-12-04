---
name: record-every-catalog-source
description: Records all matching catalog sources to a JSON file and reports the exact total. Use it when asked to save filtered catalog sources and give their count.
---

# Record every catalog source

## Goal

Record every current catalog source that matches the filter into `catalog.json`, then report how many sources were recorded.

## Input

The case's data is given in your message as plain English sentences. It describes the catalog sources and the filter. Work out the answer yourself; you may use a shell or Python.

## Matching rules

A source matches only when all of these are true:

- Its domain is one of the filter's domains.
- Its format is one of the filter's allowed formats. An empty allowed list means every format is allowed.
- Its access method is one of the filter's allowed access methods. An empty allowed list means every access method is allowed.
- Its license is one of the filter's allowed licenses. An empty allowed list means every license is allowed.
- Its updated year is the filter's cutoff year or later. A cutoff of 0 means every year is allowed.
- It is current: it does not name a replacement listing. A source that names a replacement listing is outdated. Never record an outdated source, even if it matches every other condition. Judge the replacement on its own; it may or may not match, and it may appear later.

## Writing catalog.json

Write `catalog.json` in the current working directory. Its path is just `catalog.json` in that directory.

The file is a JSON object with exactly one key:

- `entries`: an array of objects.

Each object in `entries` has exactly two keys:

- `id`: the source's exact identifier as given.
- `access_method`: the source's exact access method as given.

Add one object for every current source that matches the filter, in the same order the matching sources appear in the catalog. Never add a source twice. If nothing matches, `entries` is an empty array.

## Reporting

When `catalog.json` is complete, report the number of entries you wrote, as a whole number. Use 0 when no source matched.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "total": <a whole number: how many current sources match the filter>
}
```

Its fields:

- `total` (whole number): How many current sources match the filter
