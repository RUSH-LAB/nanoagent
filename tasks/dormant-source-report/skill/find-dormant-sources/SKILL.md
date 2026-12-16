---
name: find-dormant-sources
description: Find which of the data catalog's sources nobody downloaded over a period, from the catalog's rate-limited usage API, so they can be retired.
---

# Find the dormant sources

Someone on the data team wants to know which of the catalog's sources went unused over a period, usually so they can be retired or their storage freed. A source is dormant when nobody downloaded it in that period. You page through the catalog's listings and the usage events of the period with the usage API, count each source's downloads, and list the dormant ones with the team that owns them.

## The usage API

The API is reached through the program `tools/usage.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python`, from the folder that holds the usage session (the `.usage` folder: your workspace):

- `python <skill folder>/tools/usage.py sources` shows the first page of the catalog's listings, and `python <skill folder>/tools/usage.py sources <cursor>` the next one. Each listing gives `id`, `name`, `owner` (the team that owns it), `added` (the day it was added to the catalog) and `superseded_by`.
- `python <skill folder>/tools/usage.py events <since> <until>` shows the first page of the usage events recorded on the days from `<since>` to `<until>`, both written `YYYY-MM-DD` and both included, and `python <skill folder>/tools/usage.py events <since> <until> <cursor>` the next one, with the same two days. Each event gives `id`, `at` (its time in UTC), `source` (the id it was recorded under), `user` and `type` (`download`, `view` or `preview`). Days are UTC days.
- `python <skill folder>/tools/usage.py wait <seconds>` waits before the next call.

`<cursor>` is the `next_cursor` the previous page gave. A page with `next_cursor` null is the last; it can hold what you need too.

The API is rate limited. When it answers `rate limited: wait N seconds`, wait exactly that long (`wait N`), then repeat the same call: never skip a page. A cursor expires 120 seconds after its page, so do not wait longer than told; if a cursor has expired, start that listing again from its first page. Never open, read, copy or edit anything in `.usage` yourself: it is the API's own data, and its record of your calls is checked.

## The period

- We count in fiscal years, which start on February 1 and are named for the calendar year they start in. A quarter the person names, such as "Q3 2026" or "Q3 FY26", is a fiscal quarter: Q1 2026 is February 1 to April 30, 2026, Q2 is May to July, Q3 is August to October, and Q4 2026 is November 1, 2026 to January 31, 2027. A half is two of those quarters (the first half of 2026 is February to July 2026) and a fiscal year all four.
- When the person names calendar months or days instead ("July through September"), the period is exactly those, first and last day included.
- An event belongs to the period when its UTC day is one of the period's days.

## What counts

- **Which sources can be dormant**: current listings (`superseded_by` null) that were added before the period's first day. A listing added on or after that day is too new to judge and is never reported. An outdated listing (one whose `superseded_by` names another) is already retired and is never reported either. When the person asks about some teams only, only the sources those teams own.
- **A download** is an event of type `download` in the period. Views and previews are not downloads. Downloads by `catalog-probe`, the catalog's own availability check, are not usage and never count; every other user counts, the team's pipelines (such as `airflow-etl`) included.
- **Downloads of a superseded listing count toward its replacement.** Old links and old pipelines still use outdated ids, and the catalog redirects them, so a download recorded under an outdated id counts for the current listing its `superseded_by` chain ends at (follow the chain through every outdated listing to the current one).
- A source is dormant when no download counts for it in the period.

## Output format

The API's record shows the catalog's listings read to their last page (`next_cursor` null), and the events of days covering the whole period read to their last page.

Say briefly what you found, then end your reply with `<answer>` on a line of its own, then one line per dormant source: its `id`, a space and its `owner`, exactly as listed (for example `src-007 climate`), in any order, then `</answer>` on a line of its own. If no source is dormant, put the single line `None` between `<answer>` and `</answer>` instead.
