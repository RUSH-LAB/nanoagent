---
name: find-dead-end-pages
description: From a site crawler's outlinks export, find the pages a visitor can reach from the home page but from which a given page can never be reached.
---

# Finding dead-end pages for a target page

You have a crawler's export of every internal link on a site (`all_outlinks.csv`: `Source`, `Destination`, `Anchor Text`, one row per link, full URLs) and the page the user cares about, the **target**, named in their message. Find the pages that strand a visitor: pages they can reach from the home page from which no sequence of clicks leads to the target.

## Reading the export

- Each row is a link from `Source` to `Destination`. Links go one way: a link from A to B lets a visitor go from A to B, not back.
- A page is a URL exactly as the export writes it: two URLs that differ in any way, even only by a query string or a trailing slash, are two pages.
- A page with no links of its own appears only as a `Destination`. It is still a page.
- The crawl also picks up pages from the sitemap that nothing links to; they appear only as a `Source`.
- The home page is the URL that is just the host with a trailing `/`. Find the target by its anchor text or URL.

## Which pages count

A page is a dead end when both are true:

1. a visitor can reach it from the home page by following links (any number of clicks); and
2. from it, no path of links leads to the target, however long.

Work it out on the whole graph: everything reachable forward from the home page, minus everything that can reach the target (search backward from the target along links reversed). A dead end can still have links: pages in a loop that never leaves it, and pages whose links only lead into such a loop or to pages with no links, are dead ends too. A page nobody can reach from the home page is never a dead end, even if it cannot reach the target. The home page and the target are dead ends only if they meet both conditions (the target never does).

## Output format

Explain briefly, then end the reply with `<answer>`, one dead-end page's full URL per line as the export writes it (in any order), and `</answer>`, each on a line of its own. If there are none, the only line is `none`. For example:

```
<answer>
https://app.example.com/report-builder
https://app.example.com/message-inbox
</answer>
```
