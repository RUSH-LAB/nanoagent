---
name: save-arxiv-source
description: Find a paper on arXiv from how someone describes it (its id, abstract link, title, or authors, topic and year) and save its LaTeX source, unpacked, in a folder named by its arXiv id.
---

# Saving a paper's LaTeX source from arXiv

Someone wants the LaTeX source of a paper on arXiv, saved in a folder they name (`papers`, `refs`, ...). They may give its arXiv id, a link to it, its title, or just its authors, topic and year.

## Finding the paper

- An id or link names the paper: `1512.03385`, `hep-th/9711200` (an old-style id), `https://arxiv.org/abs/1412.6980v9` or a `/pdf/` link. Drop any version suffix (`v2`, `v9`): the id is `1412.6980`.
- Otherwise search for it: arXiv's API (`https://export.arxiv.org/api/query?search_query=ti:...` or `au:...`), OpenAlex (`https://api.openalex.org/works?search=...`) or DataCite (`https://api.datacite.org/dois?query=...&prefix=10.48550`, where an arXiv paper's DOI is `10.48550/arXiv.<id>`). Take the one paper that fits everything said about it (title, authors, year), not simply the first result: follow-ups, surveys and tutorials often share the words of a famous title.
- arXiv asks for 3 seconds between requests. If it answers 429 or 503, wait a while and try again.

## Saving the source

1. Download `https://export.arxiv.org/src/<id>` (the latest version).
2. Unpack it into `<folder>/<id>/`, where `<folder>` is the folder the person names, inside the working folder. An old-style id's slash becomes an underscore in the folder name: `refs/hep-th_9711200`.
   - Most sources are a gzipped tar archive: extract every file in it, keeping its subfolders.
   - Some are one gzipped file: save it, decompressed, as `main.tex`.
3. Leave nothing else in that folder: no downloaded archive, no extra files.

## Output format

The paper's source unpacked in `<folder>/<id>/` as above. End your reply with `<answer>` on a line of its own, then `arXiv: ` and the paper's id without a version (as `arXiv: 1412.6980` or `arXiv: hep-th/9711200`), then `</answer>` on a line of its own.
