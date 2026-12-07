---
name: check-python-snippets
description: Check every Python code block of a Markdown document for syntax errors and unclosed fences, reporting each block by its line.
---

# Checking the Python snippets of a Markdown document

Read the Markdown file and find its Python code blocks, then check that each one parses as Python. Do it in code (split the lines, track the fences, `compile` each block with `ast.PyCF_ONLY_AST`), not by eye.

## Finding the blocks

- Treat `\r\n` and `\r` as line ends, like `\n`. Lines are numbered from 1.
- A fence is a line indented by at most 3 spaces that starts with 3 or more backticks or 3 or more tildes. A backtick fence's text after the backticks may not contain a backtick.
- An opening fence starts a block. The block ends at the first later line that is a fence of the same character, at least as long as the opening one, with nothing but spaces after it. If no such line comes, the block runs to the end of the document and is not closed.
- Everything between the fences is the block's code, even lines that look like fences or headings. So a fence inside another block (say a `python` fence shown inside a four-backtick `markdown` block) does not start a block.
- When the opening fence is indented (inside a list item, say), remove up to that many leading spaces from each code line, never more than a line has.
- A block is a Python block when the first word after the opening fence is `python`, in any letter case (`python`, `Python`). `py`, `python3`, `bash`, `text` and blocks without a word are not checked.

## Checking a block

Parse the block's code as a whole. If it fails, note the line Python reports (counted within the block, from 1) and turn it into a line of the document: the opening fence's line plus that number.

## Output format

End your reply with the results inside `<answer>` and `</answer>`, one line per Python block in document order, each starting with the line number of its opening fence:

- `L: ok` when it is closed and parses;
- `L: syntax error on line M` when it is closed and fails to parse, M being the document line of the error;
- `L: not closed` when the document ends inside it and it parses;
- `L: not closed, syntax error on line M` when both.

For example `5: ok`. When the document has no Python block, the block holds the single line `none`. Nothing else goes inside the block.
