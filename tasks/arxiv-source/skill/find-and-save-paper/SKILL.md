---
name: find-and-save-paper
description: Finds a paper by arXiv id, title, authors or year, downloads its source, and returns arxiv_id, abs_url, source_url, and folder. Use for retrieving LaTeX source.
---

# Find and save paper

## Objective

Given a request that describes a specific arXiv paper, identify the paper, download its LaTeX source archive into a specified destination folder, and prepare the metadata for reporting. The request may provide the paper's arXiv identifier, a direct URL to its abstract page, its title, topic, authors, or year of publication.

## Input

Your message includes the request in plain English, together with the destination folder where the source must be saved. Use that destination folder as given.

## Finding the Paper

- If the request contains an arXiv identifier (with or without a version suffix such as `v1`) or a direct arXiv URL (e.g., `https://arxiv.org/abs/...`), use that identifier directly to locate the paper.
- Otherwise, search for the paper using the provided title, topic, authors, or year. You may query the arXiv API (e.g., via `http://export.arxiv.org/api/query`) or the arXiv website.
- From the search results, select the single paper that best matches all the details given: exact title or close match, matching author list, and publication year.
- Normalize the arXiv identifier by removing any version suffix (e.g., `1234.5678v2` becomes `1234.5678`). This normalized identifier is the canonical arXiv ID.
- The abstract page URL is always `https://arxiv.org/abs/<normalized-id>`.

## Downloading the Source

- Build the source export URL as `https://export.arxiv.org/src/<normalized-id>`.
- Create a folder named exactly `<normalized-id>` inside the destination folder. The full path is `<destination>/<normalized-id>`. Ensure this folder exists.
- Download the source archive from that export URL (typically a `.tar.gz` file) into the folder. Use your own tools (e.g., `wget`, `curl`, Python's `requests`) to fetch it.
- Extract the archive contents into the same folder. Ensure the LaTeX files (`.tex`, `.bib`, `.sty`, figures, etc.) are directly under `<destination>/<normalized-id>/`. If the archive contains a top‑level directory, move its contents up so everything sits directly in that folder.
- If the download returns an HTTP 429 (rate limited) response, stop immediately. Do **not** retry the download, make any further requests, or continue with the task. In that case, end your work without preparing an answer.

## Preparing the Answer

- Report the following:
  - The normalized arXiv identifier (without version).
  - The abstract page URL (as constructed above).
  - The source export URL you used to download the archive.
  - The folder path where the source was saved, relative to the destination folder (i.e., `<destination>/<normalized-id>`).
- Ensure the source files are actually present in that folder before reporting.
- If you hit the HTTP 429 condition, do not produce any output; simply stop.

## Additional Notes

- Use your own computational tools (shell commands, Python scripts, etc.) to fetch web resources and manage files. No other restrictions apply.
- The paper always exists; never decline the task on the basis that the paper is not found. If a search returns no matches, broaden your query or check spelling.
- Do not modify the source content after downloading.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "arxiv_id": "<the arXiv identifier, without a version>",
  "abs_url": "<the paper's arXiv abstract page>",
  "source_url": "<the arXiv URL the source archive came from, export.arxiv.org/src/<arxiv id>>",
  "folder": "<the folder the source is in, <destination>/<arxiv id>, relative to the plugin workspace>"
}
```

Its fields:

- `arxiv_id` (text): The arXiv identifier, without a version
- `abs_url` (text): The paper's arXiv abstract page
- `source_url` (text): The arXiv URL the source archive came from, export.arxiv.org/src/<arxiv id>
- `folder` (text): The folder the source is in, <destination>/<arxiv id>, relative to the plugin workspace
