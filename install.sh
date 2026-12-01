#!/usr/bin/env bash
# The only setup step, for the benchmark's side, all from lockfiles: its Python environment (uv.lock), the npm
# harnesses (benchmark/harnesses-npm), pi's runner and the run viewer's page. Making a case readies its plugin's own environment, in a copy of submissions/<plugin>/.
set -euo pipefail
cd "$(dirname "$0")"

uv sync
(cd benchmark/harnesses-npm && npm ci)
(cd benchmark/pi-runner && npm ci && npm run build)
(cd benchmark/viewer && npm ci && npm run build)
.venv/bin/python benchmark/run.py prepare
