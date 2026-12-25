# Specification: the simulated news feeds app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-reading`, `apps/news/`.

## Connector

https://github.com/tssujt/miniflux-mcp 0.9.1 at `4129c17` (MIT, LICENSE kept), for the open-source feed reader Miniflux. It was chosen because Miniflux documents its API. richardwooding/feed-mcp has more stars, but no search and no read or unread.

## Tools: 10 of 44, all reading

`get_feeds, get_feed, get_category_feeds, get_categories, get_entries, get_feed_entries, get_category_entries, get_entry, fetch_counters, get_me`

Left out: everything that changes the account or fetches, users, API keys, icons, enclosures by id, export, and two tools that give what get_entry does. Claw-Eval's service also publishes a newsletter; that is another app's work.

## Rules and sources

github.com/miniflux/v2 at `0947372`, internal/api/README.md, read on 25 December 2026

| Rule | |
|---|---|
| order | published_at, oldest first, then id; order and direction change it |
| limit | 100 by default, 1,000 at most, 0 means 1,000; total counts before the limit |
| search | title and content, all words, "phrases", or, -word |
| before, after | seconds since 1970, that second left out |
| time zones | published_at in the user's, other times in UTC |
| errors | 400 for a filter that names nothing, 404 for an id |

## Data a case supplies

`user`, `categories`, `feeds` and `entries`, all required.

```json
{"user": {"id": 1, "username": "maya", "timezone": "America/New_York"},
 "categories": [{"id": 1, "title": "AI Technology"}],
 "feeds": [{"id": 1, "title": "AI Daily", "feed_url": "https://example.org/feed.xml", "site_url": "https://example.org", "category": 1}],
 "entries": [{"id": 101, "feed": 1, "title": "...", "url": "https://example.org/1", "content": {"file": "001/article.html"}, "published_at": "2026-02-27T08:00:00Z", "tags": ["LLM"]}]}
```

## Not documented, and our choice

- The database is taken to be an English one: a search passes over PostgreSQL's English common words (the, from, what; not us). An entry must have all the others, as in Miniflux.
- Feeds and the user are shown without their settings.
