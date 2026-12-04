---
name: find-and-save-paper
description: Finds a paper from its description and saves its LaTeX source, returning the paper's arXiv ID, abstract URL, source URL, and folder. Use when asked to locate a paper and obtain its source.
---

# Find and save paper

## Objective  
You are given a request that describes a specific paper. Your job is to identify the paper, obtain its LaTeX source, and prepare the information needed to answer.

## Input  
The request is in plain English and may include the paper’s arXiv identifier (as a number or URL), its title, topic, authors, or year. Use these clues to uniquely identify the paper.

## Procedure  

1. **Identify the paper**  
   - If the request contains an arXiv ID or a direct arXiv URL, use that as the identifier.  
   - Otherwise, use the given title, topic, and authors to search for the paper. You can query online databases (such as arXiv’s search interface or the OpenAlex API) to find a single match. Pick the result that best matches all the provided details.  

2. **Retrieve metadata**  
   - Obtain the paper’s metadata: the arXiv ID, title, list of authors in order, publication date, and an abstract.  
   - When using an API like OpenAlex, you may receive the abstract as an inverted index; reconstruct the abstract by sorting the words by their position numbers and joining them with spaces.  
   - The abstract page URL is always `https://arxiv.org/abs/<paperID>` (without a version suffix).  

3. **Save the LaTeX source**  
   - The source archive can be downloaded from `https://export.arxiv.org/src/<paperID>`.  
   - Unpack it into a folder named exactly as the paper’s arXiv ID (no version) inside the destination folder the request names: `<destination>/<arxiv id>`. The archive is usually a gzipped tar of the paper's files; when it is a single gzipped file instead, save it decompressed as `main.tex`. The folder must end up holding the source files.  
   - If a source file already exists in that location, do **not** overwrite it; keep it as is.  

## Conventions and Notes  

- The arXiv ID must be given **without a version suffix** (e.g., strip any trailing `v2`, `v3`, etc.).  
- The source URL must always be of the form `https://export.arxiv.org/src/<paperID>`.  
- The folder path is relative to your working directory and uses the same arXiv ID.  

## Error Handling  

- If you attempt to download the source from arXiv and receive an HTTP 429 (rate limit) response, **stop immediately**. Do not retry, do not perform any other network calls, and do not submit your answer. The request should be considered abandoned.  

## Final Output  

After performing the above steps, you will have collected the necessary information: the paper’s arXiv ID, its abstract page URL, the source URL, and the folder location. The answer format and fields are specified elsewhere; focus only on correctly determining these values.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "arxiv_id": "<the arXiv identifier, without a version>",
  "abs_url": "<the paper's arXiv abstract page>",
  "source_url": "<the arXiv URL the source archive came from, export.arxiv.org/src/<arxiv id>>",
  "folder": "<the folder the source is in, <destination>/<arxiv id>, relative to your working directory>"
}
```

Its fields:

- `arxiv_id` (text): The arXiv identifier, without a version
- `abs_url` (text): The paper's arXiv abstract page
- `source_url` (text): The arXiv URL the source archive came from, export.arxiv.org/src/<arxiv id>
- `folder` (text): The folder the source is in, <destination>/<arxiv id>, relative to your working directory
