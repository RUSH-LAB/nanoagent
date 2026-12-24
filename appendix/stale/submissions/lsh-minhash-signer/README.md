# MinHash Signer

A `nanoagent.plugin/v0001` plugin, created by `nanoagent plugin new` with the
structure of NanoAgent's reference plugin,
[arxiv-source](https://github.com/zeyuyang8/arxiv-source).

## Tools

| Tool | Does | Code |
|---|---|---|
| `compute_signature` | Turns each shingle string into an integer, applies `num_hashes` linear hash functions `h_i(x) = (a_i * x + b_i) mod p` to them, and returns the minimum of each function as the MinHash signature | `src/plugin/minhash.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `sign-shingle-set` | Computes a MinHash signature for a set of shingles | `agent`, with `compute_signature` |

Everything is fixed by the input, so the result is reproducible:

- `p = 2^61 - 1`.
- A shingle's integer code is the first 8 bytes of the SHA-256 of its UTF-8
  text, read big-endian, mod `p`.
- `a_i = 1 + H("a:<seed>:<i>") mod (p - 1)` and `b_i = H("b:<seed>:<i>") mod p`,
  where `H` is the same 8-byte SHA-256 integer and `i` runs from 0 to `num_hashes - 1`.
- Repeated shingles count once. The signature has exactly `num_hashes` entries.

An empty shingle list, or `num_hashes` below 1, is an error.

`verifier/minhash.py` needs nothing but `hashlib`, so it recomputes the whole
signature from the task's arguments and compares it entry by entry; the task
has no reference tool. It also checks the signature's length, the modulus, the
range of each entry and the distinct count, and the input's limits (1 to 512
hash functions, at most 5000 non-empty shingles).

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
