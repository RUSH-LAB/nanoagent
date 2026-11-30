# AST Shingle Counter

A `nanoagent.plugin/v0001` plugin, created by `nanoagent plugin new` with the
structure of NanoAgent's reference plugin,
[arxiv-source](https://github.com/zeyuyang8/arxiv-source).

## Tools

| Tool | Does | Code |
|---|---|---|
| `extract_shingles` | Lists a Python snippet's AST node types in depth-first preorder, then counts every contiguous k-shingle of that sequence | `src/plugin/shingles.py` |
| `reference_shingles` | The reference answer for the task: the same sequence and counts built a second way (recursion and a hand-kept dictionary instead of a stack and `Counter`). The agent is not given it | `src/plugin/reference.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `count-ast-shingles` | Counts a Python snippet's AST k-shingles | `agent`, with `extract_shingles` |

The sequence is the snippet's node class names (`Module`, `Assign`, `Name`,
...) visited depth-first, parent before children, children in field order.
`Load`, `Store` and `Del` are left out: they say how a name is used, not what
the code is built from. A shingle is `k` consecutive entries of that sequence,
so a sequence of `n` types has `n - k + 1` of them, or none when it is shorter
than `k`. Each distinct shingle is listed once, in order of first occurrence,
with its count. A snippet that is not valid Python, or a `k` below 1, is an
error.

The verifier cannot import `ast`, but the counting needs only the standard
library: `verifier/shingles.py` recomputes every shingle, count, the total and
the distinct number from the submitted `node_types` and rejects any
difference, then `verify_task` compares `node_types` with the sequence of
`reference_shingles`, which NanoAgent pins before the agent starts.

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
