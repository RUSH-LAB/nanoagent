# Specification: the simulated scholarly search app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Branch `app-reading`, `apps/scholar/`.

## Connector

**OpenAlex's own**, https://github.com/ourresearch/openalex-mcp-server 0.5.0 at `7b1a6f63` (MIT, LICENSE kept). The schemas come from reading its source as text. The table's adityak74/mcp-scholarly (which Toolathlon runs) has only a keyword search with title, abstract and address; JackKuo666's Google Scholar server has no licence.

## Tools: 7 of 17

`search_works, get_work, resolve_references, list_citations, search_entities, get_entity, group_works`

Left out: OQL (calculate_works, check_oql, read_docs, the `oql` argument), analyze_works, read_reviews, the reranker, random previews, and correcting one's own profile. Sentences about them are cut from the descriptions, nothing is reworded.

## Rules and sources

help.openalex.org, read on 25 December 2026

| Rule | Source |
|---|---|
| words side by side are joined by AND; AND, OR, NOT, brackets, "phrases"; citations raise a work's relevance by at most half | api/searching |
| field:value filters, `,` `|` `!` `>` `<` ranges; ids, never names | api/filtering |
| groups: the most first, none for works without a value | api/grouping |
| retracted, withdrawn and removed works are hidden unless asked for or found by id | data/works/pulled |
| cited_by_count counts all of OpenAlex | data/works/attributes |
| last known institutions are those of the latest year | data/authors |
| labels exact, likely, uncertain, none for a reference | the connector's references.ts |

## Data a case supplies

`works` (required), `authors`, `institutions`, `sources`, `topics`, `funders`, `publishers`, linked by OpenAlex ids. Counts may be the real ones; left out, they are counted from the data.

```json
{"works": [{"id": "W2963403868", "title": "Attention Is All You Need", "publication_date": "2017-06-12", "type": "preprint", "arxiv": "1706.03762",
            "authors": [{"author": "A1", "institutions": ["I1"]}, {"name": "Niki Parmar"}], "source": "S1", "oa_status": "green", "oa_url": "https://arxiv.org/pdf/1706.03762",
            "topics": ["T1"], "keywords": ["Transformer"], "abstract": "...", "cited_by_count": 90000, "referenced_works": []}],
 "authors": [{"id": "A1", "name": "Ashish Vaswani"}],
 "institutions": [{"id": "I1", "name": "Google", "country": "US", "type": "company"}],
 "sources": [{"id": "S1", "name": "arXiv", "type": "repository", "is_oa": true}],
 "topics": [{"id": "T1", "name": "Natural Language Processing Techniques", "subfield": {"id": 1702, "name": "Artificial Intelligence"}, "field": {"id": 17, "name": "Computer Science"}, "domain": {"id": 3, "name": "Physical Sciences"}}]}
```

## Not documented, and our choice

- When no work has all the words, those with the most of them, at least half, are shown. Mode semantic is any word.
- Free-text references are matched by our own rules with the connector's thresholds.
- Top 10% and 1% are a percentile of 0.9 and 0.99.
- A real work the data lacks is `none`, so a case must hold all that its text cites.

## Changed after the review (358335eb0)

- A title cited without its subtitle is found, as `likely` when the year or an author agrees.
- When no work has all the words of a query, the answer's `note` says so and names the missing words. `group_works` never counts such works.
- A filter value that OpenAlex does not have is refused with the valid values: types, statuses, country and language codes.
- Works named by id in `raw_filter` are shown even when retracted.
- `2015-`, `-2010` and `publication_date:>2015-01-01` work. Institution types are the institutions' own.
- A DOI may have `<` and `>`. A note of ours says when a reference's title does not fit its DOI's paper.
