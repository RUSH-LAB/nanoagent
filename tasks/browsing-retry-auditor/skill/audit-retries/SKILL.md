---
name: audit-retries
description: Find which actions a web-browsing agent retried after they failed, and how many later attempts each got, from the agent's run log.
---

# Audit retries in a browsing agent's run log

A run log records, step by step, the page the agent was on (its URL), the action it took there (such as `click:checkout`) and whether that action succeeded or failed. Logs come in different forms (a JSON Lines trace, a plain text log, a CSV export); only the action steps matter, and every action step has a step number, a URL, an action and its outcome. Ignore every other record (run start and end, model calls, debug lines, warnings, crashes).

## 1. Turn each URL into a page state

The same page shows up under many URLs, so compare pages by their page state:

1. Drop the scheme (`https://`) and anything from `#` on.
2. Lowercase the host and the path, and remove trailing slashes from the path (a bare `/` stays `/`).
3. Drop the query parameters that are noise, whatever their value: `sid`, `session`, `ts`, `t`, `ad`, `ad_id`, `utm_source`, `utm_campaign` and `ref` (matched ignoring case). Keep every other parameter exactly as written, `name=value`.
4. Sort the kept parameters in plain character order and join them with `&`.

The page state is host, path, then `?` and the kept parameters if any remain. For example, `https://Shop.Example.com/Search/?sid=9f&sort=price&q=lamp#top` becomes `shop.example.com/search?q=lamp&sort=price`.

## 2. Count retries

Take the action steps in step order and group them by (page state, action), the action exactly as the log writes it. In each group, find the first failed attempt. Every attempt after it, whether it succeeded or failed, is a retry. A group with no failure, or whose only failure is its last attempt, has no retries and is left out.

For example, outcomes ok, fail, fail, ok give 2 retries; fail, ok gives 1; ok, ok, fail gives none.

## Output format

End your reply with `<answer>` on a line of its own, then one line per retried (page state, action), in any order, then `</answer>` on a line of its own. Each line is:

```
<page state> | <action> | <retries>
```

For example `shop.example.com/cart | click:checkout | 3`. When nothing was retried, the only line is `none`.
