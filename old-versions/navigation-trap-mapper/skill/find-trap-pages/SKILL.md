---
name: find-trap-pages
description: Finds all pages reachable from the start that can never get to the target. Use it when asked to identify trap pages on a website.
---

# Find trap pages

## Goal

Identify every “trap page” on the site.

## Definition

A trap page is a page that both:

- can be reached by following links from the start page, and
- cannot reach the target page by any sequence of links.

This includes pages with no outgoing links, loops or rings with no route out to the target, and pages whose links only lead into such places. The graph is directed: a link from A to B does not mean B can reach A.

## Rules

- Use only the pages and links supplied in the message.
- Page labels use `p` followed by exactly two digits. The message states how many pages exist; the labels run from `p00` through `p` plus that number minus one.
- Keep leading zeros when comparing labels.
- A page is in the answer only if it is reachable from the start page.
- A page is not in the answer if there is any path from it to the target page, even if it also has paths into traps.
- The target page is never in the answer.
- The start page is not automatically safe; it is a trap if it cannot reach the target.
- Pages not reachable from the start page are ignored.
- Report each trap page once.

## How to work it out

1. Build a directed graph from the supplied page links.
2. Mark every page reachable from the start page by following links.
3. Mark every page that can reach the target page by following links backwards from the target.
4. The trap pages are the pages marked in step 2 but not marked in step 3.

If the target page is not reachable from the start page, then no reachable page is marked in step 3, so every page reachable from the start page is a trap page.

You may use the shell, Python, or any other tool to compute this; the supplied data is complete, so the answer should be derived from that data alone.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "trap_pages": [
    "<string>"
  ]
}
```

Its fields:

- `trap_pages` (list): Every page reachable from the start page from which the target can never be reached

List `trap_pages` sorted from smallest to largest (numbers by value, text A to Z in plain character order).
