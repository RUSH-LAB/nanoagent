#!/usr/bin/env bash
# The report's incremental-memory protocol (Sections 4 and 8), from the repository's top:
#   bash reports/ah315/run_incremental.sh
# For each case k from 006 to 010: rebuild codex-recall's memory from every verified run of the cases before k
# (harnesses/codex-recall/build_library.py before=k), record its harness version and size in incremental.json, then run
# case k of every task three times on codex-recall, five at a time. Each step finishes before the next memory is built.
# The baseline, plain codex, is brought to three runs of the same cases the same way (harness=codex).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
MODEL=deepseek/deepseek-v4.1-flash-1017
TASKS=(mnist-math shape-scene-qa tic-tac-toe-best-move tsp-map cinema-seat-map receipt-top-item photo-editor caption-writer svg-chart-qa puzzle-solver)
MANIFEST=reports/ah315/incremental.json
echo '{"versions": {}, "memory": {}}' > "$MANIFEST"
for k in 6 7 8 9 10; do
    case=$(printf '%03d' "$k")
    built=$(uv run --quiet harnesses/codex-recall/build_library.py before="$k" 2>&1 | head -1)
    git add harnesses/codex-recall
    version=$(uv run --quiet python -c "import sys; sys.path.insert(0, 'benchmark'); import run; print(run.harness_version('codex-recall'))")
    python3 - "$MANIFEST" "$case" "$version" "$built" <<'EOF'
import json, re, sys
path, case, version, built = sys.argv[1:]
programs, entries, candidates, pairs = map(int, re.search(r"(\d+) verified programs .* -> (\d+) library entries \((\d+) LSH candidate pairs checked instead of (\d+)\)", built).groups())
data = json.load(open(path))
data["versions"][case] = version
data["memory"][case] = {"programs": programs, "entries": entries, "candidates": candidates, "pairs": pairs}
json.dump(data, open(path, "w"), indent=1)
open(path, "a").write("\n")
EOF
    echo "case $case: codex-recall $version ($built)"
    for task in "${TASKS[@]}"; do
        for _ in 1 2 3; do echo "$task"; done
    done | xargs -P 5 -I {} ./run.sh run task={} harness=codex-recall "case='$case'" model="$MODEL" repeats=3
done
