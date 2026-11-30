# Markdown Code Auditor

A `nanoagent.plugin/v0001` plugin, created by `nanoagent plugin new` with the
structure of NanoAgent's reference plugin,
[arxiv-source](https://github.com/zeyuyang8/arxiv-source).

## Tools

| Tool | Does | Code |
|---|---|---|
| `audit_markdown` | Extracts the Python code blocks and the section headings of a Markdown document and checks that every block parses as Python | `src/plugin/audit.py` |
| `reference_audit` | The reference answer for the task: the same audit written a second way (an index-walking scanner and `compile` instead of a regex line machine and `ast.parse`). The agent is not given it | `src/plugin/reference.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `audit-explanation` | Audits the Python code and headings of a Markdown explanation | `agent`, with `audit_markdown` |

The Markdown rules are a small, fixed subset of CommonMark:

- A fence is a line of three or more backticks or tildes, indented by at most
  three spaces. A backtick fence's info text may not contain a backtick.
- A block is Python when the first word of its info text is `python`, in any
  case. Other fences are skipped whole, so nothing inside them counts.
- A fence closes at a line of the same character, at least as long, with
  nothing after it. A block that is never closed runs to the end of the
  document and is reported with `closed: false`.
- The block's `code` is the lines between the fences, each with up to the
  opening fence's indent removed, joined by `\n`. `line` is the opening
  fence's line number from 1.
- A heading is an ATX heading outside any fence: one to six `#`, then a space
  or tab, then non-blank text, with an optional closing run of `#`. Setext
  headings are not recognised.
- `\r\n` and `\r` count as line ends.

Every block is reported, valid or not: `valid` says whether the code parses
as Python and `error` says why not. `all_valid` is true when every block is
closed and valid, which includes a document with no blocks.

The verifier cannot import `ast`. `verifier/markdown.py` extracts the blocks
and headings itself, line by line, and requires the submitted ones to be
exactly those; it also checks that each `error` is empty exactly when its
block is `valid` and that `all_valid` follows from the blocks. Whether a block
parses is judged by `reference_audit`, which NanoAgent pins before the agent
starts: `verify_task` compares each block's `valid` with the reference's.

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
├── .env             # environment variable NAMEs this plugin needs, never values
├── src/plugin/      # the MCP server: __main__.py, its IMPLEMENTATIONS, and the plugin's own modules
├── tests/
├── ui/              # how the page draws the outputs: renderers.js and renderers.css
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
```

NanoAgent passes the folder the plugin may write to as `NANOAGENT_WORKSPACE`.
This plugin writes nothing there.
