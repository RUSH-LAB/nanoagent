# apps/playwright: a browser over a case's stored pages

Named `playwright`, not `browser`: `browser` is a Hermes toolset, and `./run.sh check` refuses an app of that name.

Copied from Microsoft's Playwright MCP server 0.0.88 (github.com/microsoft/playwright-mcp at 5c51bcf7), whose code is in
github.com/microsoft/playwright at ba4fc360, packages/playwright-core/src/tools/backend. Apache-2.0; LICENSE also holds Playwright's NOTICE.

## Tools
Copied: browser_navigate, _navigate_back, _snapshot, _find, _click, _type, _fill_form, _select_option, _press_key (Enter), _tabs, _close.
Ours, a real server has none: browser_bookmarks (list, add, remove), browser_history (search the visits).
Left out: scripts, screenshots, coordinates, resize, drag, hover, upload, dialogs, console, network, wait_for.
Refused by name: selectors, regex, filename, boxes, isolatedContext, other mouse buttons and held keys, keys but Enter, links that are not http(s),
buttons that only a page's script handles, and a form's reset button.

## What a case supplies
- `pages` (required): {url, title, type, content}, as in apps/web-pages, content maybe {"file": "001/page.html"}. An error page adds `status` (400 or
  more); a status without content is a site that does not answer.
- `forms`: what a POST does, {url, when, opens}. `url` is the form's action. The first whose `when` fields were all sent so decides the page; the last
  of an address, and only it, has no `when`. A `when` can lead to an error page for a wrong value.
- `bookmarks` {url, title}; `visited` {url, title, date}, the oldest first.
- A GET form needs no rule: store the page of the address it makes, such as /search?q=moss. `forms` may name the page for every other query there,
  {url, method: "get", opens}, such as the site's own "no results"; typing such an address opens it too. Without it they are unreachable. Where
  there is such a rule, a query that differs from a stored page's only in case or spaces ("Moss", " moss ") opens that page, the exact one first, then
  the first in `pages`; other forms of a word ("mosses") do not. Every other address is compared as written. GET searches are not in `sent` but in `visited`, with their address.
- `sent`, `tabs`, `current` are the app's own. A verifier reads `sent`: {url, page, fields, opens}; a field sent more than once has a list.

Style sheets are not read, so mark what they hide before saving a page, in the browser's console:
`document.querySelectorAll("body *").forEach(e => { if (getComputedStyle(e).display == "none") e.hidden = true })`

Flatten shadow roots too: what is in a `<template shadowrootmode>` is not shown (five saved Venmo pages lose their header and footer that way).

## Example (made up, only to show the form)
```json
{
  "pages": [
    {"url": "https://www.example.org/", "title": "Example Library", "type": "text/html", "content": "<h1>Library</h1><form action=/search><label>Search <input name=q></label><button>Go</button></form><form action=/renew method=post><label>Card <input name=card required></label><label>Weeks <select name=weeks><option>2<option>4</select></label><button>Renew</button></form>"},
    {"url": "https://www.example.org/search?q=moss", "title": "Results", "type": "text/html", "content": "<h1>1 result</h1><p>Gathering Moss, on the shelf</p>"},
    {"url": "https://www.example.org/none", "title": "Results", "type": "text/html", "content": "<h1>No results</h1><a href=/>New search</a>"},
    {"url": "https://www.example.org/renewed", "title": "Renewed", "type": "text/html", "content": "<h1>Your loan is renewed</h1>"},
    {"url": "https://www.example.org/too-long", "title": "Not renewed", "type": "text/html", "content": "<h1>4 weeks is not possible for this book</h1>"}
  ],
  "forms": [
    {"url": "https://www.example.org/renew", "when": {"weeks": "4"}, "opens": "https://www.example.org/too-long"},
    {"url": "https://www.example.org/search", "method": "get", "opens": "https://www.example.org/none"},
    {"url": "https://www.example.org/renew", "opens": "https://www.example.org/renewed"}
  ],
  "bookmarks": [{"url": "https://www.example.org/", "title": "Library"}],
  "visited": [{"url": "https://www.example.org/", "title": "Example Library", "date": "2026-01-05"}]
}
```
Renewing for 2 weeks leaves in `sent`:
`{"url": "https://www.example.org/renew", "page": "https://www.example.org/", "fields": {"card": "77", "weeks": "2"}, "opens": "https://www.example.org/renewed"}`

## Rules, and choices where the real one differs or nothing is documented
- Snapshot: a port of Playwright's ariaSnapshot.ts, ariaSnapshotDistiller.ts, roleUtils.ts, ariaSnapshotRenderer.ts, yaml.ts. No iframes' contents.
- Forms: html.spec.whatwg.org, form-control-infrastructure. Checked before sending: required, min, max, minlength, maxlength, step, the form
  of numbers, dates, times and emails. Not checked: pattern, the form of a url. An untouched range or colour sends the value a browser gives it.
- Refs are fPeE, element E of the case's page P, so one of another page is refused. The real server counts anew at each load.
- What a click acts on has a ref even when it holds only an icon that a style sheet draws.
- Every snapshot is in the answer; the real server writes the one after a click to a file.
- A failed call changes nothing; the real one keeps the fields filled before the failure.
- An address not stored fails with net::ERR_CONNECTION_TIMED_OUT. http/https, www., a last /, parameter order and tracking parameters do not matter.
- A form that is not valid is an error with a message like Chrome's; the real page shows it in a bubble that a snapshot does not have.
- Pages do not change after a POST: a cart or a sign-in shows only on the page the form opens.
