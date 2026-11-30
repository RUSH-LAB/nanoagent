#!/usr/bin/env bash
# Runs a benchmark script with the secrets in .env: ./run.sh <run|sweep|summary|make_cases|view> [key=value ...]
set -euo pipefail
cd "$(dirname "$0")"

if [[ ! -f .env ]]; then
    echo "run.sh: no .env here; put OPENROUTER_API_KEY=... in .env" >&2
    exit 1
fi
set -a
. ./.env
set +a
if [[ -z "${OPENROUTER_API_KEY:-}" ]]; then
    echo "run.sh: .env sets no OPENROUTER_API_KEY" >&2
    exit 1
fi
if [[ $# -lt 1 || ! $1 =~ ^(run|sweep|summary|make_cases|view)$ ]]; then
    echo "usage: ./run.sh <run|sweep|summary|make_cases|view> [key=value ...]" >&2
    exit 1
fi
script=$1
shift
exec .venv/bin/python "benchmark/$script.py" "$@"
