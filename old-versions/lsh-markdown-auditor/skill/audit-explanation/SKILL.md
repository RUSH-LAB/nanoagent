---
name: audit-explanation
description: Checks Python code blocks and ATX headings in a Markdown document, reporting each block's validity, closure, and heading details. Use when asked to audit Markdown code and headings.
---

# Audit explanation

## Identifying fenced blocks and Python code blocks

- Scan the document line by line, from the top. A line opens a fenced block when it has up to three leading spaces, then a run of three or more backticks (`) or three or more tildes (~), then an info string (the rest of the line, possibly empty). A backtick run whose info string itself contains a backtick does not open a block.
- Every such opening line starts a fenced block, whatever its info string. The block ends at the first later line that has up to three leading spaces, then a run of the same character (all backticks or all tildes) at least as long as the opening run, then nothing but optional spaces or tabs. A line that does not meet that, such as a run followed by an info string, is part of the block's content, not its end. If no such line comes before the end of the document, the block is unclosed and runs to the end of the document.
- After a block ends, scanning resumes on the line after its closing fence, where another block may open.
- A fenced block is a Python code block when the first whitespace-separated word of its info string, compared case-insensitively, is `python`. Only Python code blocks are reported; other fenced blocks are not reported, but they still take up their lines as described here.
- Record the position of each Python code block in document order, starting from 0. Also record the line number (1-based) of its opening fence.

## Extracting the code of a block

- The code is the text between the opening and closing fences (or between the opening fence and the end if unclosed), i.e., every line after the opening fence and before the closing fence (or the last line).
- For each such line, remove up to the number of leading spaces that the opening fence had: if the opening fence starts with N spaces, strip at most N leading spaces from each code line (if a line has fewer, strip all of them).
- Join the resulting lines with newline characters.

## Checking validity of Python code

- For each Python block, parse its code with standard Python syntax checking (e.g., `ast.parse` or `compile`).
- If parsing fails, record the error message. If the error has an associated line number (within the code block, starting at 1), format the error as `line N: message`; otherwise, use just `message`.
- For a block that parses successfully, the error is empty.

## Identifying ATX headings

- No line of any fenced block (Python or not, including its opening and closing fence lines, and every line to the end of the document for an unclosed one) is ever a heading.
- Any other line is an ATX heading if it has up to three leading spaces, then one to six `#` characters, immediately followed by a space or tab, and then some non-blank text.
- The level is the number of `#` characters.
- The title is the text after those `#` characters, trimmed of leading and trailing spaces and tabs. If it then ends in a run of `#` characters with a space or tab right before that run, the run is removed and the title trimmed again; a run of `#` with no space or tab before it is part of the title.
- Record the line number (1‑based) of each heading.

## Overall validity

- After examining all blocks, compute overall validity: it is true only if every Python block is both closed (has a proper closing fence) and valid (parses without error). If there are no Python blocks at all, overall validity is also true.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "blocks": [
    {
      "index": <a whole number: position among the document's Python blocks, from 0>,
      "line": <a whole number: line number, from 1, of the block's opening fence>,
      "code": "<the block's lines between the fences, joined by newlines>",
      "closed": <true or false: false when the document ends before the closing fence>,
      "valid": <true or false: true when the code parses as Python>,
      "error": "<why the code does not parse, or an empty string when it does>"
    }
  ],
  "headings": [
    {
      "level": <a whole number: number of # characters, 1 to 6>,
      "title": "<the heading text, without the # characters>",
      "line": <a whole number: line number, from 1>
    }
  ],
  "all_valid": <true or false: true when every block is closed and valid; also true when there are no blocks>
}
```

Its fields:

- `blocks` (list): Every Python code block, in document order
  - `index` (whole number): Position among the document's Python blocks, from 0
  - `line` (whole number): Line number, from 1, of the block's opening fence
  - `code` (text): The block's lines between the fences, joined by newlines
  - `closed` (true or false): False when the document ends before the closing fence
  - `valid` (true or false): True when the code parses as Python
  - `error` (text): Why the code does not parse, or an empty string when it does
- `headings` (list): Every ATX heading outside code blocks, in document order
  - `level` (whole number): Number of # characters, 1 to 6
  - `title` (text): The heading text, without the # characters
  - `line` (whole number): Line number, from 1
- `all_valid` (true or false): True when every block is closed and valid; also true when there are no blocks
