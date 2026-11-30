# Commit Semver Bump

A `nanoagent.plugin/v0001` plugin, made from the structure of NanoAgent's
reference plugin, [arxiv-source](https://github.com/zeyuyang8/arxiv-source).
It works out the next semantic version and changelog from conventional commit
messages.

## Tools

| Tool | Does | Code |
|---|---|---|
| `parse_commit` | Parses a message's header (`type(scope)!: description`) and footers, and classifies it as breaking, feature, fix, other or not conventional | `src/plugin/parse.py` |
| `bump_version` | Raises a `MAJOR.MINOR.PATCH` version by one level, resetting the lower parts | `src/plugin/bump.py` |

### Tasks

| Task | Does | Runner |
|---|---|---|
| `parse-commit` | Reads a commit message as a conventional commit | `tool`, with `parse_commit` |
| `bump-version` | Raises a version by one level | `tool`, with `bump_version` |
| `next-release` | Works out the next version and changelog groups from the commits | `agent`, with `parse_commit` and `bump_version` |

The rules:

- A header is conventional when it is a lowercase type, an optional scope of
  lowercase letters, digits and hyphens in parentheses, an optional `!`, then
  `: ` and a description that does not start with a space.
- A commit is breaking when it has the `!` or a body line starting
  `BREAKING CHANGE: ` or `BREAKING-CHANGE: `. Otherwise `feat` is a feature,
  `fix` and `perf` are fixes, and any other type is other.
- The release level is the highest any commit needs: major for breaking, minor
  for a feature, patch for a fix. While the major version is 0, a breaking
  change needs only minor.
- Versions are three plain numbers without leading zeros: no `v` prefix,
  pre-release or build part.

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
├── src/plugin/      # the MCP server: __main__.py, its IMPLEMENTATIONS, and one module per tool
├── tests/           # the tools' tests and the verifier's
├── ui/              # outputs are drawn from their JSON Schema
├── product/         # the product page a catalog shows: product.yaml and icon.svg
└── verifier/        # deterministic verifier package
```

The tools parse with regular expressions. `verifier/` parses commits and
versions again by splitting strings, so a header one of them reads wrongly
shows up as a disagreement. For `next-release` it checks the level, the next
version and each changelog group, in order, against its own reading of every
commit.

## Develop and run

```bash
uv sync --extra dev
uv run pytest
```

The plugin needs no network and no environment variables.
