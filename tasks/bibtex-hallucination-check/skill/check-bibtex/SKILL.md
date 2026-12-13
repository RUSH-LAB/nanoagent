---
name: check-bibtex
description: Check every entry of an LLM-generated BibTeX file against the lab's library.bib and say whether each one is real or hallucinated.
---

# Checking a generated .bib against the library

You get two BibTeX files: the lab's **library**, where every entry has already been checked by hand, and a file of entries a language model wrote. Go through the generated file entry by entry. An entry is **real** only if it is exactly the same as an entry in the library. Anything else is **hallucinated**: there is no partial credit, and an entry that is nearly right is still hallucinated. Use only the two files, nothing from the internet or from memory.

## Reading the files

An entry is `@type{key,` followed by its fields, `name = value`, separated by commas (a comma after the last field is allowed), and a closing `}`. A value is written in braces `{...}`, in double quotes `"..."`, or bare when it is a number (`year = 2019`). Text outside the entries, such as `%` comment lines at the top, is not part of any entry.

## When two entries are the same

Two entries are the same when they have the same type and the same fields, and every field's value is identical character for character. Everything inside a value counts as written: case, braces inside the value, punctuation, LaTeX commands such as `{\"u}`, the dash in a page range, a `doi:` or `https://doi.org/` in front of a DOI. A generated entry that adds a field the library entry lacks (a `url`, say), or leaves out one it has (a `month`), is not the same entry.

Only these differences don't count, because BibTeX itself treats them as no difference:

- The citation key. It is the writer's own label: the same entry under another key is the same entry, and a generated entry under a key the library also uses proves nothing about its content.
- The order of the fields, and the layout between them: indentation, line breaks, a trailing comma.
- Upper or lower case in the entry type and the field names (`@Article` is `@article`, `Title` is `title`).
- How a value is delimited: `{2019}`, `"2019"` and `2019` are the same value.
- Blanks inside a value: a run of spaces, tabs or line breaks is one space, and blanks at either end of a value are dropped, so a title wrapped over two lines is the same title.

The library may hold two entries for one paper, such as a preprint and the published version. A generated entry is real when it is the same as either one, and hallucinated when it mixes them, such as the published version's venue with the preprint's year.

## Output format

Explain briefly what made each hallucinated entry differ, then end the reply with the answer between `<answer>` and `</answer>`, on lines of their own, holding one line per entry of the generated file, in the order they appear there, and nothing else: the entry's key as written in the generated file, a colon, a space, and `real` or `hallucinated`. For example:

```
<answer>
smith2020deep: real
Lee2019: hallucinated
</answer>
```
