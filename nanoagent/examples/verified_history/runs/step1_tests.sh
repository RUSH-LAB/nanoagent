#!/usr/bin/env bash
set -euo pipefail
cd "$(git rev-parse --show-toplevel)/nanoagent"
exec .venv/bin/python examples/verified_history/step1_tests.py
