---
name: check-bibtex
description: Check every entry of an LLM-generated BibTeX file against a verified reference .bib and say whether each one is real or hallucinated.
---

# Checking a generated .bib against the verified references

You get two BibTeX files: a **reference** file of entries that have already been verified, and a **raw** file of entries a language model wrote. For every key of the raw file, decide whether its entry is **real** (it is an exact match of some reference entry, once both are read into the schema below) or **hallucinated** (anything else). Use only the two files. A raw entry is compared with every reference entry: its key never matters for matching, so a raw entry may match a reference entry with another key, and having the same key as a reference entry proves nothing.

## 1. Reading a file

- **Entries.** An entry starts on a line whose first non-blank character is `@`, and its text runs up to the next such line (or the end of the file). Text before the first such line is ignored. An entry is `@type{key,` followed by its fields and the entry's closing `}`; after that brace only blank text may follow. The type is a word, case ignored (`@ARTICLE` is `@article`). The key is what stands between the entry's first `{` and the first comma after it, spaces trimmed.
- **Fields.** Each field is `name = value`, with a comma between two fields; a comma after the last field is allowed. Field names ignore case (`Title` is `title`). Blanks and line breaks between the parts don't matter.
- **Values.** A value is one or more pieces joined by `#` (the pieces' texts are put together, nothing in between). A piece is a text in braces `{...}` (it ends at the brace that balances the opening one), a text in double quotes `"..."` (it ends at the first `"` outside braces; braces inside must balance), a number written bare (`year = 2019`), or a macro name written bare.
- **Macros.** `@string{name = value}` defines a macro, usable in the entries after it in the same file; it is not an entry and gets no verdict. A later `@string` of the same name replaces the value for the entries after it; entries before it keep the earlier value. Macro names ignore case. The month names `jan`, `feb`, ..., `dec` are always defined, as `January`, ..., `December`. `@comment{...}` is ignored completely.
- **Unparseable.** An entry is unparseable if its text does not have exactly this form: braces that never balance, a quoted value that never ends, two fields without a comma between them, a field without `=` or without a value, the same field given twice (case ignored), a bare word that is no defined macro, text after the closing brace. An unparseable entry is never an exact match: it is **hallucinated**. The next entry still starts at the next line beginning with `@`.

## 2. The schema

The registered schema has four entry types, each with required and optional fields. `@conference` is another name for `@inproceedings`.

| Type | Required fields | Optional fields |
|---|---|---|
| `article` | author, title, journal, year | volume, number, pages, month, doi |
| `inproceedings` | author, title, booktitle, year | pages, publisher, month, doi |
| `book` | author, title, publisher, year | isbn, doi |
| `phdthesis` | author, title, school, year | month, doi |

- A raw entry of any other type (`@misc`, `@online`, `@techreport`, ...) is not in the schema: **hallucinated**. So is one missing a required field.
- Fields that are neither required nor optional for the entry's type (`url`, `abstract`, `keywords`, `note`, `editor`, `address`, or a `journal` in an `inproceedings`, ...) are ignored completely, whatever they hold.
- An author list ending in `and others` is incomplete and never an exact match: **hallucinated**.

## 3. Normalising values

Compare every schema field after normalising it. In every field, first turn LaTeX accents into the accented letter: `\'`, `` \` ``, `\^`, `\"`, `\~`, `\=`, `\.` followed by a letter or a braced letter (`\"u`, `\"{u}`, `{\"u}` are all `ü`), and `\c`, `\v`, `\u`, `\H`, `\k` followed by a braced letter or a space and a letter (`\c{c}`, `\c c` are `ç`, `\v{s}` is `š`). An accented letter typed directly is the same letter, but never the same as the plain letter: `M{\"u}ller` is `Müller`, which is not `Muller`. `\&` is `&`.

- **Text** (title, journal, booktitle, publisher, school): remove every `{` and `}`, turn each run of blanks and line breaks into one space, trim, and ignore case. Nothing else changes: punctuation, hyphens and words must agree exactly.
- **author**: split the list at the word `and` (any case, with blanks around it) where it is outside braces. Each name has a family name and given names:
  - `Family, Given` (one comma outside braces): the family name is everything before the comma.
  - `Given Family` (no comma): split into words at blanks outside braces (a braced group is one word). The family name is the last word, together with the words directly before it that start with a lowercase letter (`van`, `der`, `de`, `la`, `von`, ...), but never the first word. So `Pieter van der Berg` and `van der Berg, Pieter` are the same person. A name of one word (such as a braced organisation, `{Open Science Collaboration}`) is all family name.
  - The family name is compared as text (above). The given names are compared only by their initials: split them at blanks, dots and hyphens, and take the first letter of each piece, case ignored. `John Ronald`, `J. R.`, `J.R.` and `Jon R.` all give `J R`; `Jean-Paul` and `J.-P.` give `J P`; `J.` alone gives `J`, which differs from `J R`.
  - Two author lists are equal when they have the same number of names and each name, in order, has the same family name and the same initials.
- **pages**: split at a dash (a run of `-`, `–` or `—`, with any blanks around it). `123--130`, `123-130`, `123 – 130` are all 123 to 130. When both ends are numbers and the last one has fewer digits than the first, it is short for the first's leading digits plus its own: `1234--56` is 1234 to 1256, `1998--2003` stays as it is. A single page (`e1002345`) is compared as it stands.
- **doi**: remove a leading `https://doi.org/`, `http://doi.org/`, `https://dx.doi.org/`, `http://dx.doi.org/` or `doi:`, then ignore case.
- **year, volume, number**: as whole numbers when they are all digits (`07` is `7`), else as text.
- **month**: a month's English name, its three-letter abbreviation or its number 1 to 12, case ignored, are the same month (`mar`, `{March}`, `"3"`).
- **isbn**: remove blanks and hyphens, ignore case.

## 4. The verdict

A raw entry is **real** when some reference entry has the same type (after `@conference` → `@inproceedings`), every required field of the type equal after normalising, and every optional field the raw entry gives present in that reference entry and equal to it. A raw entry may leave out an optional field the reference entry has; it may not add one the reference entry lacks, nor give a different value. Anything else is **hallucinated**: one changed author, initial, page, year, venue or DOI is enough.

**Duplicate keys.** Keys ignore case, as in BibTeX: `Smith2020` and `smith2020` are the same key. A key that appears more than once in the raw file cannot say which entry it cites, so it is **hallucinated**, whatever its entries hold.

The reference file holds only verified entries in the schema.

## Output format

Explain briefly what decided the hallucinated entries, then end the reply with the answer between `<answer>` and `</answer>`, on lines of their own, holding one line per distinct key of the raw file, in the order the keys first appear, and nothing else: the key spelled as at its first appearance, a colon, a space, and `real` or `hallucinated`. For example:

```
<answer>
smith2020deep: real
Lee2019: hallucinated
</answer>
```
