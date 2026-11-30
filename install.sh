#!/usr/bin/env bash
# The only setup step, for the benchmark's side: its Python environment, pi's runner, the run viewer's
# page and the harnesses' pinned npx packages. Making a case readies its plugin's own environment, in a copy of submissions/<plugin>/.
set -euo pipefail
cd "$(dirname "$0")"

uv sync
(cd benchmark/pi-runner && npm ci && npm run build)
(cd benchmark/viewer && npm ci && npm run build)
.venv/bin/python benchmark/run.py prepare
