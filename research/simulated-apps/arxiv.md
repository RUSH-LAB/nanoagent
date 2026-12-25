# Specification: the simulated arXiv app

Written 25 December 2026. Nobody signed in, no key was used, nothing from a cloned repository was run. Built on branch `app-arxiv`, `apps/arxiv/`.

## Connector

**arXiv MCP Server** 0.8.3, https://github.com/blazickjp/arxiv-mcp-server at `d9c98930` (Apache-2.0, LICENSE kept). It covers both rows, arXiv and arXiv LaTeX sources, so one connector is enough. arXiv has no official one.

| Candidate | Licence | Why not |
|---|---|---|
| takashiishida/arxiv-latex-mcp `b47b3139` | Apache-2.0 | LaTeX only; the server above reads LaTeX too |
| DTap `dt_arena/mcp_server/research` `09416d38` | Apache-2.0 | returns HTML pages, mixed with Semantic Scholar and a shell; no versions or LaTeX |

`connector.json` was read from the source's syntax tree, with nothing run.

## Tools: 12 of 19

`search_papers, get_abstract, download_paper, list_papers, read_paper, get_paper_outline, read_paper_section, search_paper_text, get_paper_latex, list_paper_latex_sections, get_paper_latex_section, export_citations`

Left out: `semantic_search`, `reindex` (a local model), `citation_graph` (Semantic Scholar's data), `watch_topic`, `check_alerts`, `list_watches`, `unwatch_topic` (standing alerts). No tool uploads a paper, as DTap's environment can: the connector has none.

## Rules and sources

| Rule | Source |
|---|---|
| Fields ti, au, abs, co, jr, cat, rn, all; AND, OR, ANDNOT; brackets; phrases; submittedDate in GMT | info.arxiv.org/help/api/user-manual.html, 5.1 |
| `published` is version 1's date; no version in an id means the latest | the same, 5.1.1 and 5.2 |
| Form of ids, old and new | info.arxiv.org/help/arxiv_identifier.html |
| A replacement or withdrawal is a new version; a withdrawn one has no text; earlier ones stay | info.arxiv.org/help/versions.html |
| The categories | arxiv.org/category_taxonomy |
| Unprefixed words are looked for in title and abstract; pages, storage, "kept newer version", citations, LaTeX includes | the connector's code |

The manual is silent on these; about 70 queries to the public API that day showed them: words side by side mean OR; operators group from the right (`a AND b OR c` is `a AND (b OR c)`); words match by stem, without case or accents; common words alone match nothing; the words of a name come in any order; `word*` and `cat:cs.*` work; `cat:cs` finds nothing; an open bracket is HTTP 400; an unknown version is not found.

## Data a case supplies

`papers` is all that arXiv has. A later version gives only what it changes; `text` (Markdown) and `latex` belong to one version, and a withdrawn one has neither. `downloads` is optional, and the only thing a call changes.

```json
{"papers": [{"id": "1706.03762", "versions": [
   {"submitted": "2017-06-12T17:57:34Z", "title": "Attention Is All You Need", "authors": ["Ashish Vaswani", "Noam Shazeer"],
    "abstract": "The dominant sequence transduction models ...", "categories": ["cs.CL", "cs.LG"], "comment": "15 pages, 5 figures",
    "text": "# Attention Is All You Need\n\n## 1 Introduction\n\n..."},
   {"submitted": "2017-06-19T16:49:45Z", "text": "...", "latex": {"main.tex": "\\documentclass{article} ... \\input{intro}", "intro.tex": "\\section{Introduction} ..."}}]}],
 "downloads": [{"id": "1706.03762", "version": 1}]}
```

## Not documented, and our choice

- Relevance is BM25 over the case's papers, newest first among equals; stems are Porter's; common words are Lucene's list.
- Words are the shared ones (`apps.words`, `apps.has`): Wi-Fi finds wifi, 10,000 is 10000. Porter's stems stay on top, since arXiv's live search joins critical and criticality, distillation and distilling, and `apps.has` does not.
- Refused by name: `author:` and other wrong field names, `id:`, `-word`, `+word`, `~`, `word^2`, a wildcard inside a word, `cat:cs` (use `cs.*`), queries over 2,000 characters or 20 brackets deep, dates not YYYY-MM-DD or reversed, max_results below 1. arXiv answers several of these with an empty list.
- Text is served as if from arXiv's HTML. A version without text or LaTeX is an error that names the versions that have it and gives the version's comment, where a withdrawal says why.
- Sections of a text are its Markdown headings; the real server also guesses headings from plain lines.
- search_paper_text also passes over accents, line breaks and kinds of dash.
- Section ids count the headings; they are not the paper's own numbers.
- An id must have the month of version 1 (GMT) or the next, an archive arXiv had, and a number above 0; an author is one name, written forwards.
- `resource_uri` is left out of search results: apps.py serves no resources.
- Categories in the data must be arXiv's own; ACM and MSC classes and archives retired before 2007 (cmp-lg) are not taken.
