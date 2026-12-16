---
name: check-publication-license
description: Decide whether a derived dataset may be published under a given license by walking its lineage to its sources, and list the sources that block it and the sources to credit.
---

# Can we publish this dataset under that license?

Someone on a data team wants to publish one of the team's derived datasets under a license (CC BY, CC0, ODbL, ...) and asks whether they may, and whom they have to credit. The answer comes from the sources the dataset was really built from, found by walking its lineage, checked against the team's own license compatibility table. Never answer from what you know about licenses in general: the team's table decides.

## The files

- **The lineage manifest** (YAML) lists the team's own datasets under `datasets`. Each has a `name`, a human `title` (the name people use for it), usually an `owner` and a `description`, and `inputs`: a list whose items are either `dataset: <name>`, another dataset of the manifest, or `source: <id>`, an external source in the catalog. The manifest also holds datasets that have nothing to do with the one asked about. Lines starting with `#` are YAML comments, not inputs.
- **The catalog export** (CSV) has one row per external source the team has registered, with at least `id`, `name`, `publisher`, `license` and `superseded_by` (the id of the source that replaces it, or empty).
- **The license compatibility table** (CSV) is the team's own. Its first column, `input license`, names a license a source may have; the column `credit required` says (`yes` or `no`) whether a source under that license must be credited; every other column is named after a license the team may publish under, and its cell says (`yes` or `no`) whether a source under the row's license may go into a dataset published under the column's license. A `notes` column, if present, only explains.

## Walking the lineage

1. Find the dataset the person asks about: the manifest dataset whose `title` (or `name`) is the one they mean.
2. Follow its inputs. A `dataset:` input is one of the team's datasets: follow its inputs in turn, to any depth. A `source:` input is an external source: it is where the walk stops. The team's own datasets carry no license of their own; only the sources reached decide the answer.
3. The sources of the dataset are every source reached this way, each counted **once**, however many paths lead to it.

## Judging each source

Look the source up in the catalog by its `id`, and its license up in the table's row of that license, in the column of the license the person wants to publish under (the column naming that license; "CC BY" means the table's CC BY column, whatever version it is named with).

- **A superseded source still binds its own license.** The lineage records what was really used: if the catalog says a source was superseded, the dataset was still built from the old source, so it is the old source's license that counts, and the old source that is credited. Never swap in the replacement, and being superseded alone neither blocks nor clears anything.
- A source **blocks** publication when its row's cell in the target column is `no`.
- A source also **blocks** when its license cannot be checked: its id is not in the catalog, its `license` is empty, or its license is not a row of the table. Nobody can publish data whose terms the team has not cleared.
- The dataset **may be published** under the license when no source blocks.
- A source **must be credited** when its license's `credit required` is `yes`. The credit list holds every source of the dataset that must be credited, each once, whether or not publication is allowed (a blocking source is credited too if its row says so). A source that blocks because its license cannot be checked is not credited.

## Output format

Explain briefly what you found, then end your reply with `<answer>` on a line of its own, then these lines, then `</answer>` on a line of its own:

- `Allowed: yes` or `Allowed: no`;
- one line `Blocking: <source id>` per source that blocks, or the single line `Blocking: none` when none does;
- one line `Credit: <source id>` per source to credit, or the single line `Credit: none` when there is none.

Source ids are written exactly as the lineage manifest gives them. Each source appears at most once in the `Blocking` lines and at most once in the `Credit` lines; the order of the lines is free. For example:

```
<answer>
Allowed: no
Blocking: osm-gb-extract-2024
Credit: osm-gb-extract-2024
Credit: ons-census21-ts001
</answer>
```
