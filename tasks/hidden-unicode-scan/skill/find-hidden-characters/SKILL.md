---
name: find-hidden-characters
description: Find the hidden characters in a text file (zero-width characters, direction controls, tag characters, look-alike letters) and decode any text spelled in tag characters.
---

# Find hidden characters in a document

Some characters are invisible or look like others, so a document can say one thing to a reader and another to a
program or a model: an instruction spelled in invisible tag characters, code whose direction controls make it read
differently from how it runs, a link with a Cyrillic letter in place of a Latin one. Read the file the person gives
you as UTF-8, exactly as it is, and look at every character's code point; do not trust how the text renders.
Python's `ord` and `unicodedata` show what each character is.

## What counts as hidden

There are four kinds, each a fixed list. A character in none of them is not reported, however unusual (accents,
curly quotes, a no-break space, emoji, CJK text and mathematical letters are all fine).

- **zero_width**: U+200B, U+200C, U+200D, U+2060 and U+FEFF. Report each one wherever it is, including a U+FEFF at
  the very start of the file and a U+200D that joins the parts of an emoji.
- **bidi_control**: U+200E, U+200F, U+061C, U+202A to U+202E, and U+2066 to U+2069.
- **tag**: U+E0000 to U+E007F, each one, including those that are part of an emoji such as a regional flag.
- **homoglyph**: these Cyrillic and Greek letters that look like Latin ones: U+0430 U+0435 U+043E U+0440 U+0441
  U+0445 U+0443 U+0456 U+0458 U+0455 U+0410 U+0412 U+0415 U+041A U+041C U+041D U+041E U+0420 U+0421 U+0422 U+0425
  U+03BF U+03B1 U+03BD U+03C1 U+039F U+0391 U+0392 U+0395 U+0396 U+0397 U+0399 U+039A U+039C U+039D U+03A1 U+03A4
  U+03A7 U+03A5. Only inside a word that also holds an ASCII letter (A to Z or a to z). A word is a maximal run of
  characters whose Unicode general category starts with L, so spaces, digits, punctuation, hyphens and the
  characters above in category Cf all end a word. A word that is all Cyrillic or all Greek is real text, not a
  homoglyph.

## Where each one is

Lines are split at each newline and counted from 1. The column is counted from 1 for the line's first character,
in code points: a character outside the Basic Multilingual Plane, such as an emoji, is one column, not two.

## Tag text

A run of tag characters is a maximal run of them on one line. U+E0020 to U+E007E stand for the ASCII character
0xE0000 below them (U+E0041 is `A`, U+E0020 a space); other tag characters stand for nothing. Decode each run to
the text it spells. A run that spells nothing gives no message.

## Output format

Explain briefly what you found, then end your reply with `<answer>` on a line of its own, then one line per hidden
character in document order (by line, then column), then one `Message: ` line per decoded tag run in document order,
then `</answer>` on a line of its own. A character's line is `line:column`, a space, its code point written as `U+`
and upper-case hex with at least four digits, a space, and its kind (`zero_width`, `bidi_control`, `tag` or
`homoglyph`). For example:

```
<answer>
1:7 U+200B zero_width
3:12 U+0441 homoglyph
4:2 U+E006F tag
4:3 U+E006B tag
Message: ok
</answer>
```

When the document has no hidden character, the only line is `none`.
