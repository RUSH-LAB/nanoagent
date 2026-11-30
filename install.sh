#!/usr/bin/env bash
# The only setup step: the benchmark's environment, pi's runner, the harnesses' pinned npx packages,
# and every task's own Python environment (tasks/<plugin>/.venv).
set -euo pipefail
cd "$(dirname "$0")"

uv sync
(cd benchmark/pi-runner && npm ci && npm run build)
.venv/bin/python benchmark/run.py prepare
