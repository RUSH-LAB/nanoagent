# Dead-End Escape Route Planner

A `nanoagent.plugin/v0001` plugin. An agent must cross a simulated website from its start page to a
target page while avoiding the actions an "already-tried" memory says failed before. The site hides
broken links, a two-page loop and a two-page dead end. The agent submits its route, and a
deterministic verifier replays it against the full map of the site.

The site is built from an integer seed alone (SHA-256 of the seed and a counter), so a seed always
gives the same pages, links, memory and shortest route, on any machine. No network is used.

## Tools

| Tool | Does | Code |
|---|---|---|
| `start_episode` | Gives the start page, the target's title and the already-tried memory | `src/plugin/tools.py` |
| `open_page` | Shows a page's title, whether it is the target, and its actions | `src/plugin/tools.py` |
| `take_action` | Tries up to 20 actions; reports `moved` or `broken` and the next page with its title and actions | `src/plugin/tools.py` |
| `map_site` | The whole site and its shortest route: the task's reference, never shown to the agent | `src/plugin/tools.py` |

The site itself is built in `src/plugin/site.py`.

### Tasks

| Task | Does | Runner |
|---|---|---|
| `escape-dead-end` | Reach the target page within `max_steps` without repeating failed actions | `agent`, with `start_episode`, `open_page` and `take_action`; reference `map_site` |

The verifier (`verifier/route.py`) accepts a `reached` route only when it starts on the start page,
every step is an action that exists on its page, is not broken, lands where the map says and starts
where the last step landed, no step is in the memory or taken twice, it ends on the target and it
takes at most `max_steps` steps. Its score is `shortest / taken`. An `out_of_reach` answer is valid
only when the shortest route is longer than `max_steps`.

## Layout

```text
.
├── nanoagent.yaml   # manifest: id, runtime, permissions, tools, tasks
├── contract.py      # each tool's and task's typed input and output
├── README.md
├── LICENSE
├── pyproject.toml
├── uv.lock
├── .gitignore
├── .env             # environment variable NAMEs this plugin needs (none)
├── src/plugin/      # the MCP server, the site generator and the tools
├── tests/           # tests of the site, the tools and the verifier
├── ui/              # outputs are drawn from their JSON Schema
├── product/         # the product page: product.yaml and icon.svg
└── verifier/        # deterministic verifier package
```

## Develop and run

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
```

Publishing checks every plugin rule: push the plugin to a public GitHub repository and submit its
URL on RUSH Lab.
