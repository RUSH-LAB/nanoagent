# Contributing to Harbor reports

Run the same checks locally before opening a pull request. The package names below are the names in the Python project manifests.

## Required CI

CI events: `push`, `pull_request`.
Runner: `ubuntu-latest`.
Pinned checkout action: `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683`.
Pinned uv setup action: `astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951`.

| Package | Check | Command |
| --- | --- | --- |
| `harbor-reports` | Install | `uv sync --frozen --extra dev` |
| `harbor-reports` | Test | `uv run --frozen pytest tests -q` |
| `harbor-reports` | Lint | `uv run --frozen ruff check src` |
| `harbor-reports` | Build | `uv build --offline --no-build-isolation` |
