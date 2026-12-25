# Specification: the simulated CourtListener app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-reading`, `apps/courtlistener/`.

## Connector

**Free Law Project's own**, https://github.com/freelawproject/courtlistener-mcp 1.3.4 at `d7257970` (BSD-2-Clause, LICENSE kept). Its input schemas come from its client, freelawproject/courtlistener-api-client 2.3.5 at `1796d4bd` (same licence); they were read as syntax trees and turned into JSON Schema by pydantic, as the server does. The table's khizar-anjum/courtlistener-mcp is not the maker's and has not changed since September 2025.

## Tools: 9 of 31

`search, get_more_results, read_document, search_document, call_endpoint, get_endpoint_item, get_endpoint_schema, get_choices, analyze_citations`

Left out: alerts, tags, prayers and the wiki (they change an account), get_api_usage, extract_citations, resume_citation_analysis, get_counts. 13 of 45 endpoints; financial disclosures, Supreme Court filings and parties/attorneys endpoints are out. DTap's 27 research tools on CourtListener are all covered. Its statute search, matters, drafts and filings are not CourtListener's: they belong to a firm's own desk.

## Rules and sources

wiki.free.law/c/courtlistener/help/ (where courtlistener.com/help/ now leads), read on 25 December 2026

| Rule | Source |
|---|---|
| words are joined by AND; OR, NOT, -, "phrases" without stemming, brackets, field:term, [a TO b] | search/advanced-search-and-query-techniques |
| only published opinions unless a stat_ filter names others; r nests at most 3 documents, more_docs; missing dates last; snippet = first 500 characters | api/rest/v4/search |
| 3 days ago, -2m, past 1 year; month 30 days, year 365 | search/use-relative-date-queries... |
| citation statuses 200, 300, 404 | api/rest/v4/citation-lookup |
| ranges include both ends, cited_gt and cited_lt too | the site's code, cl/lib/elasticsearch_utils.py |

## Data a case supplies

One list per endpoint, items as the REST API gives them, related items by id. Only `courts` is required. Lists of children are worked out. The docstring has the rest.

```json
{"courts": [{"id": "scotus", "full_name": "Supreme Court of the United States", "citation_string": "SCOTUS"}],
 "people": [{"id": 2, "name_first": "John", "name_last": "Roberts"}],
 "dockets": [{"id": 101, "court": "scotus", "case_name": "Riley v. California", "docket_number": "13-132", "date_argued": "2014-04-29"}],
 "clusters": [{"id": 501, "docket": 101, "case_name": "Riley v. California", "date_filed": "2014-06-25", "judges": "Roberts", "citations": ["573 U.S. 373"], "citation_count": 4500, "precedential_status": "Published"}],
 "opinions": [{"id": 601, "cluster": 501, "type": "020lead", "author": 2, "html_with_citations": {"file": "001/riley.html"}}],
 "opinions_cited": []}
```

## Not documented, and our choice

- Relevance is BM25; when nothing has all the words of a plain query, the closest items are shown. semantic=true is a search by any word.
- A court the case lacks is refused; get_choices lists those there are.
- Endpoints answer newest id first.
- eyecite is replaced by our own finder of citations: reporters by their shape (a number, abbreviations or capitals, a page), short forms, id., supra; laws and journals are listed, not checked. cites:(501) finds what cites cluster 501.
- A real case the data lacks is not_found, so a case must hold all that its text cites.
