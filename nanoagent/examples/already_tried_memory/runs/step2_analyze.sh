#!/usr/bin/env bash
# Tables and the main figure from step 1's grid: outputs/step2_analyze/report/.

set -euo pipefail

cd "$(git rev-parse --show-toplevel)/nanoagent"
.venv/bin/python \
    examples/already_tried_memory/step2_analyze.py \
    config=examples/already_tried_memory/configs/step2_analyze.yaml \
    home=examples/already_tried_memory/outputs/step2_analyze \
    -- "$@"
