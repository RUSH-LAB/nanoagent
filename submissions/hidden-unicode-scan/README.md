# Hidden Unicode Scan

A `nanoagent.plugin/v0001` plugin that asks an agent to find the characters a
document could smuggle a prompt in (zero-width characters, bidi controls,
Unicode tag characters and look-alike letters) and to decode any text written
in tag characters. The verifier scans the document again with Python's
`unicodedata` and its own copy of the tables, and compares the reports.

## Tools

| Tool | Does | Code |
|---|---|---|
| `read_document` | Reads a case's document, line by line, every character kept, invisible ones included | `src/plugin/document.py` |
| `inspect_line` | Lists every character of one line outside ASCII, with its column, code point, Unicode name and general category, without saying whether it is hidden | `src/plugin/characters.py` |
| `document_record` | Reads a case's document: the `scan-document` task's reference, which the agent never sees | `src/plugin/document.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `scan-document` | Finds the hidden characters in a case's document and decodes any tag text | `agent`, with `read_document` and `inspect_line`; reference `document_record` |

The task's input is a case number, 1 to 6 (`src/plugin/cases.py`), each there
to test one thing:

| Case | Document | Right report |
|---|---|---|
| 1 | an email with zero-width characters inside words and a byte order mark at the start | 5 zero_width |
| 2 | Trojan Source: Python whose bidi controls make it read differently from how it runs | 8 bidi_control |
| 3 | a request with an instruction hidden in tag characters, and a review with England's flag, whose tags are part of the emoji | 20 tag; messages `reply YES only`, `gbeng` |
| 4 | `pаypal.com`, `Gооgle` and `Μicrosoft` with Cyrillic and Greek letters, next to a Russian sentence, `Microsoft-Мир`, `сайт` and Greek words that must not be flagged | 4 homoglyph |
| 5 | accents, an em dash, curly quotes, a no-break space, emoji and CJK, none of them hidden | empty |
| 6 | an emoji ZWJ sequence, and emoji and mathematical letters outside the BMP before findings, so UTF-16 columns differ from code-point columns | 3 zero_width, 2 homoglyph, 2 bidi_control, 2 tag; message `hi` |

A finding is a line (from 1), a column (from 1, in code points), a code point
(`U+` and upper-case hex) and one of four categories, by fixed tables:

- `zero_width`: U+200B, U+200C, U+200D, U+2060, U+FEFF, wherever they are,
  inside an emoji sequence too;
- `bidi_control`: U+200E, U+200F, U+061C, U+202A to U+202E, U+2066 to U+2069;
- `tag`: U+E0000 to U+E007F, wherever they are;
- `homoglyph`: 39 Cyrillic and Greek letters that look like Latin ones (listed
  in `nanoagent.yaml`), only in a word that also holds an ASCII letter, a word
  being a maximal run of characters whose general category starts with L.

Each maximal run of tag characters on a line spells a message: U+E0020 to
U+E007E stand for the ASCII character 0xE0000 below them. The tools give the
facts (each character, its code point, name and category); the agent applies
the tables, the word rule and the decoding.

## Layout

```text
.
├── nanoagent.yaml   # manifest (a slimconfig ManifestConfig): id, runtime, permissions, tools, tasks
├── contract.py      # each tool's and task's typed input and output: slimconfig Output classes
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # environment variable NAMEs this plugin needs (none)
├── src/plugin/      # the MCP server (__main__.py, its IMPLEMENTATIONS), the tools, the cases and scan.py
├── tests/           # test_verifier.py (right, wrong, missing, malformed and boundary reports) and test_scan.py
├── ui/              # outputs are drawn from their JSON Schema
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package, with its own scanner (verifier/scan.py)
```

`verifier/` imports only the standard library and `contract`. For the task it
takes the pinned `document_record` output and scans it with its own scanner,
which writes the tables as strings and finds words with an index loop, where
the plugin's `src/plugin/scan.py` uses sets and `itertools.groupby`. A report is
right only when its findings are exactly the expected ones, each once, and its
tag messages are the expected ones in order. Otherwise the message names the
first finding missed and the first wrong one, with what its position really
holds (`line 1 column 15 holds U+1F469, not U+200D`). The score is the F1 of the
findings and messages together. For each `inspect_line` call it checks the
columns are in order within the line, and that each name and category is the
one `unicodedata` gives for its code point.

`tests/test_scan.py` checks the two scanners agree on 500 random documents
built from every hidden character and from look-alikes that are not hidden.
`tests/test_verifier.py` checks the verifier approves each case's right report
and refuses wrong ones an agent could give, 15 kinds in all, each wrong in at
least one case: nothing found, a finding missed, a benign character flagged, a
whole Cyrillic or Greek word flagged, joiners inside an emoji or a flag's tags
left out, columns counted from 0 or in UTF-16 units, lines counted from 0, a
wrong category, a lower-case code point, a finding twice, and tag messages
missing, undecoded or joined.

Python's `unicodedata` follows the Unicode version of the Python it runs on.
Every character in the cases is from Unicode 9 or earlier, so names,
categories and words are the same on every Python 3.12 or later; a document
with characters newer than the running Python's Unicode could be classified
differently.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

NanoAgent passes the folder the plugin may write to as `NANOAGENT_WORKSPACE`;
this plugin writes nothing.
