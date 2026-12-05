#!/usr/bin/env bash
# Run the grid, then step 2 on every cell recorded so far (its tables and cell rows are printed, so
# they survive a RUSH Lab session that is wiped when it ends). Extra arguments are overrides, e.g.:
#   bash examples/already_tried_memory/runs/step1_run_grid.sh "run_conditions=[none]"
# A rerun with the same folder skips the cells already recorded.

set -euo pipefail

cd "$(git rev-parse --show-toplevel)/nanoagent"
out=examples/already_tried_memory/outputs
plugins=$out/plugins
mkdir -p "$plugins"
for pin in \
    webmem-dead-end-loop@8f5eeed6684a3a3e528e44d017d687b2d4724645 \
    webmem-broken-checkout@81fa22ac3d97c325abc77a55b7d3aadc7757e4b0 \
    webmem-noisy-catalog@fe7bafcbe9af6a64115febb64bd96fb65b9eff83 \
    webmem-search-dead-links@2da344982a73c5ccf3357a6f0c74c10a1d0eaee3 \
    webmem-linear-signup@9d2cdb4098539bebf063206e6447e05fff190ab6; do
    id=${pin%@*} commit=${pin#*@}
    [ -d "$plugins/$id" ] || git clone -q "https://github.com/cccjoshua/$id" "$plugins/$id"
    git -C "$plugins/$id" cat-file -e "$commit^{commit}" 2>/dev/null || git -C "$plugins/$id" fetch -q
    git -C "$plugins/$id" checkout -q "$commit"
    (cd "$plugins/$id" && uv sync -q --frozen)
done
.venv/bin/python \
    examples/already_tried_memory/step1_run_grid.py \
    config=examples/already_tried_memory/configs/step1_run_grid.yaml \
    home=$out/step1_run_grid \
    -- "$@"
bash examples/already_tried_memory/runs/step2_analyze.sh
