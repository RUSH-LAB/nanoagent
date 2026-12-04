#!/usr/bin/env bash
# Tables and the main figure from step 1's grid: outputs/step2_analyze/report/. The tables and the
# cell rows are also printed, because a RUSH Lab terminal session is wiped when it ends: what it
# printed is what survives (copy it, or find it in the session's trace).

set -euo pipefail

cd "$(git rev-parse --show-toplevel)/nanoagent"
report=examples/already_tried_memory/outputs/step2_analyze/report
.venv/bin/python \
    examples/already_tried_memory/step2_analyze.py \
    config=examples/already_tried_memory/configs/step2_analyze.yaml \
    home=examples/already_tried_memory/outputs/step2_analyze \
    -- "$@"
for table in task0 summary paired; do
    echo "===== $table.md"
    cat "$report/$table.md"
done
echo "===== cells.csv"
cat "$report/cells.csv"
echo "===== end"
