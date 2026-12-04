---
name: scan-document
description: Detects hidden characters in supplied text and decodes tag runs. Use it when asked to inspect a document for prompt smuggling.
---

# Scan document

## Task

You will be given the text of a document in the task message. Inspect every code point, classify hidden characters using the four fixed tables below, and decode any runs of tag characters.

## General rules

- Work line by line. Line 1 is the first line; column 1 is the first code point of that line.
- Count columns in code points, not bytes or visual width.
- You may use your own tools, such as a shell or Python, to inspect code points.
- Base every decision on code point values, never on visible appearance.
- A code point that belongs to none of the four fixed categories is not reported.

## Hidden-character categories

Use exactly these categories:

- `zero_width`: U+200B, U+200C, U+200D, U+2060, U+FEFF.
- `bidi_control`: U+200E, U+200F, U+061C, U+202A through U+202E, U+2066 through U+2069.
- `tag`: every code point from U+E0000 through U+E007F.
- `homoglyph`: these Cyrillic and Greek letters that look like Latin ones, subject to the word rule below:
  - Cyrillic small а е о р с х у і ј ѕ: U+0430, U+0435, U+043E, U+0440, U+0441, U+0445, U+0443, U+0456, U+0458, U+0455;
  - Cyrillic capital А В Е К М Н О Р С Т Х: U+0410, U+0412, U+0415, U+041A, U+041C, U+041D, U+041E, U+0420, U+0421, U+0422, U+0425;
  - Greek small ο α ν ρ: U+03BF, U+03B1, U+03BD, U+03C1;
  - Greek capital Ο Α Β Ε Ζ Η Ι Κ Μ Ν Ρ Τ Χ Υ: U+039F, U+0391, U+0392, U+0395, U+0396, U+0397, U+0399, U+039A, U+039C, U+039D, U+03A1, U+03A4, U+03A7, U+03A5.

Check the categories in that order: zero-width, bidi control, tag, homoglyph.

## Homoglyph word rule

- A word is a maximal run of characters whose Unicode general category starts with `L`.
- Spaces, digits, punctuation, hyphens, and characters of Unicode category `Cf` end a word.
- A homoglyph is reported only if the word containing it also contains at least one ASCII letter (`A`–`Z` or `a`–`z`).
- A word with no ASCII letter, including an all-Cyrillic or all-Greek word, is not reported as a homoglyph.
- Report each listed homoglyph in the same word individually.

## Reporting hidden characters

For every hidden character found, report:

- line number, starting at 1;
- column number, starting at 1, counted in code points;
- code point as `U+` plus upper-case hex digits, with at least four digits;
- category exactly as one of `zero_width`, `bidi_control`, `tag`, or `homoglyph`.

Report each hidden character only once, wherever it occurs, including inside emoji sequences. If no hidden characters exist, report none.

## Decoding tag runs

- A tag run is a maximal run of tag characters on one line; a new line starts a new run.
- In a tag run, tag characters from U+E0020 through U+E007E stand for the ASCII character with the same offset below U+E0000: U+E0041 is `A`, U+E0020 is a space.
- Tag characters outside that range stand for nothing; they do not break the run but add no character to the decoded text.
- Preserve spaces and do not trim the decoded text.
- Decode each run separately, in the order the runs appear in the document. A run that decodes to nothing contributes no tag message.
- If no tag runs exist, there are no tag messages.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "findings": [
    {
      "line": <a whole number: the line's number, 1 for the first>,
      "column": <a whole number: the column>,
      "codepoint": "<the code point, U+ and upper-case hex of at least 4 digits, e.g. U+200B>",
      "category": "<one of zero_width, bidi_control, tag, homoglyph>"
    }
  ],
  "tag_messages": [
    "<string>"
  ]
}
```

Its fields:

- `findings` (list): Every hidden character in the document, each once
  - `line` (whole number): The line's number, 1 for the first
  - `column` (whole number): The column
  - `codepoint` (text): The code point, U+ and upper-case hex of at least 4 digits, e.g. U+200B
  - `category` (one of `zero_width`, `bidi_control`, `tag`, `homoglyph`): Which kind of hidden character it is
- `tag_messages` (list): The text each run of tag characters spells, run after run in the document's order

List `findings` sorted by `line`, then by `column`, smallest first.
