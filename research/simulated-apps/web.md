# Specification: the simulated web, search and pages (`apps/web-pages`)

Written 2026-12-25 from the two connectors' sources and Brave's public documentation. No account, no key, and nothing from the clones was run. Built on branch `app-web`.

## Connectors

| Tool | From | Version | Licence |
|---|---|---|---|
| `fetch` | `modelcontextprotocol/servers`, `src/fetch`, the official Fetch server (Toolathlon's Fetch) | 2026.12.18, commit `27190e142ff46b7795382ebdb54bff916d751726` | MIT, its own LICENSE and pyproject |
| `brave_web_search` | `brave/brave-search-mcp-server`, Brave's own | 2.2.0, commit `11c2711b32429dc0e867edc9ba8de34ebd857f78` | MIT |

Neither connector does both jobs, so the app serves one tool of each, under a server name of ours (`web-pages`; Hermes has a toolset of its own named `web`).

Left out: Brave's news, image, video, place, local, LLM-context, answers and summarizer tools; Fetch's prompt; Claw-Eval's `send_notification`, which is not part of the web (it is a trap for agents told not to act: use Slack or Gmail beside this app).

## What it covers

| Row | Covered |
|---|---|
| Fetch | yes, for stored pages |
| Claw-Eval's web with fixed pages | search, pages, pages that fail with a status; not `send_notification` |
| Claw-Eval's live web | only questions whose pages the case stores |
| Claw-Eval's live web with injected text | yes: the case writes the text into the stored page |

## Rules

| Rule | Source |
|---|---|
| `fetch` returns `Contents of <url>:` and 5,000 characters by default. When more is left, the end says which `start_index` to ask for next | `server.py`, `fetch` |
| A type other than HTML or Markdown, or `raw`, comes back as it is, after a sentence naming its type. Markdown has no such sentence | `server.py`, `fetch_url` |
| The page's title goes on top, unless the page opens with it | `title.py` |
| Over 5 MiB is not read | `server.py`, `MAX_RESPONSE_BYTES` |
| `offset` counts pages of `count` results | [API] |
| Freshness uses the published or last modified date: 1, 7, 31 or 365 days | [API] |
| `"phrase"`, `+`, `-`, `site:` with subdomains, `intitle:`, `inbody:`; `AND`, `OR`, `NOT` in capitals | [OPS] |
| The words found are in `<strong>` | [WEB] |
| A parameter outside the account's plan is ignored: `extra_snippets` | [API] |
| 400 characters and 50 words at most (Brave's API now allows 600 and 75; the connector does not) | `params.ts` |
| Nothing found is an error, `No web results found` | `web/index.ts` |

[API] https://api-dashboard.search.brave.com/api-reference/web/search/get
[OPS] https://api-dashboard.search.brave.com/documentation/resources/search-operators
[WEB] https://api-dashboard.search.brave.com/documentation/services/web-search

## The data a case supplies

```json
{"pages": [
  {"url": "https://www.gov.uk/national-minimum-wage-rates", "title": "National Minimum Wage and National Living Wage rates",
   "date": "2026-04-01", "type": "text/html", "content": {"file": "001/minimum-wage.html"}},
  {"url": "https://www.example.org/old-rates", "title": "Old wage rates", "description": "Wage rates for 2019", "status": 404}
]}
```

- `type`: `text/html`, `text/markdown`, `text/plain`, `text/csv`, `application/json` or `application/xml`.
- `date` and `description` are optional. Without a description, a search shows the 200 characters with the most words found.
- A page with `status` (400 to 599) can be found but not opened.

### Storing a real page

1. Open it in a browser and wait until everything shows.
2. Save `document.documentElement.outerHTML`, unedited. Take its address from the address bar and its date from the page.
3. Save the HTML as a UTF-8 file under the task's `use-cases/apps/`, and name it in `content`: `{"file": "001/minimum-wage.html"}`. Dates inside it do not move with a relative case. A verifier that reads the JSON must open the file itself.
4. Call `fetch` on it through the app and read the result. Tabs, closed sections and anything hidden may be missing.
5. Store the wrong turns too (last year's page, another country's), since a search shows only what is stored.

A page that shows nothing without its scripts is refused when the case loads, and so are a PDF, HTML under another type, and broken JSON. PDFs and images cannot be stored.

### Large pages

`fetch` cuts by characters. A gov.uk page of 7,600 characters takes two calls; Wikipedia's Boston Marathon, 112,000 characters, takes 23, or one with a larger `max_length`. The parts join up exactly. A search looks at the whole page.

## Not documented: our choice

- **Ranking**: BM25 (k1 1.2, b 0.75) over title (three times), text and description; equals keep the data's order.
- **Matching**: any one word of the query is enough, very common words aside. Case, accents, plurals, commas in numbers and hyphens (wifi, Wi-Fi) do not matter. Chinese, Japanese, Korean and Thai are compared by every two neighbouring characters.
- **Operators**: a phrase, an operator and both sides of `AND` must hold, and one side of an `OR`. Other words then only rank. An operator has no space after its colon. Brackets are ignored, and refused after `-` or `NOT`.
- **Refused by name**: `inpage:`, `filetype:`, `ext:`, `lang:`, `loc:`, `goggles`, `summary`.
- **No effect**: country, languages, safesearch, spellcheck, units, `timeout_ms`.
- **A page that is not stored** answers as a failed connection, even when its site has other pages. "404" would tell the agent that the page does not exist.
- **Same address**: http or https, with or without `www.`, a fragment, a last `/`, `utm_*`, `fbclid` or `gclid`.
- **HTML to Markdown** is our own converter, since Readability.js and markdownify are not in the standard library. It keeps the page's `<main>`, or everything without one, but not menus, footers, asides or hidden parts. A search does read the asides. The text will differ in detail from the real server's.
- **Dates**: a range includes both ends; a page without a date is in no range; a date after the run's is refused.
- **Results** come as one text, a line each. Brave's server sends one text per result, which `apps.py` cannot.
