---
name: escape-dead-end
description: Rebuilds a seeded simulated website and finds the shortest usable route from its start page to its target page, avoiding broken and already-tried actions.
---

# Escape dead end

## Task

You are given a seed, a step limit and the exact procedure that builds a small website from that seed: its pages, each page's actions (`a0`, `a1`, ... in order), where each action leads, which actions are broken, and a memory of actions already tried. Rebuild the site exactly as described, then find a route from the start page to the target page. You have no live site to explore: everything comes from rebuilding it, and you may use a shell or Python for that (Python's `hashlib` gives SHA-256).

## Rebuilding the site

- Follow the procedure step by step, in the order written. Every draw and every shuffle uses the next draw counter, so doing any step out of order, skipping a shuffle whose result looks unused, or drawing an extra value changes everything after it.
- A shuffle is always a fresh Fisher-Yates shuffle of a copy of the list, as the procedure defines it.
- Page titles and link labels do not affect the route, but the draws and shuffles that make them must still happen.

## A usable route

- The route starts on the start page. Each step takes one action on the page you are on and moves to the page that action leads to; the next step starts on that page.
- Never take a broken action, and never take an action in the tried memory.
- Never take the same action on the same page twice.
- Take the shortest such route (fewest steps). If several routes are equally short, any one of them is fine.

## Outcome

- If the shortest usable route has at most the step limit's number of steps, `status` is `reached`, `steps` lists the route in order, each with the page it is taken on, the action id and the page it leads to, and `final_page_id` is the target page.
- Otherwise `status` is `out_of_reach`, `steps` is `[]` and `final_page_id` is the start page.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of reached, out_of_reach>",
  "steps": [
    {
      "page_id": "<the page the action is taken on>",
      "action_id": "<the action taken>",
      "next_page_id": "<the page the action leads to>"
    }
  ],
  "final_page_id": "<the page the route ends on>"
}
```

Its fields:

- `status` (one of `reached`, `out_of_reach`)
- `steps` (list): The route from the start page, in order; empty when out_of_reach
  - `page_id` (text): The page the action is taken on
  - `action_id` (text): The action taken
  - `next_page_id` (text): The page the action leads to
- `final_page_id` (text): The page the route ends on
