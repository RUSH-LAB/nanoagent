"""What the build pipeline's steps share: where the build lives, the dataset, and small helpers.

The pipeline (development only, never run by the plugin) builds src/plugin/data/{catalog,envs,pythons}.json:

    uv run --frozen python -m plugin.tools_dev.dataset      # Hugging Face parity, digests, revision
    uv run --frozen python -m plugin.tools_dev.pythons      # python-build-standalone sha256 per platform
    uv run --frozen python -m plugin.tools_dev.envs         # one hashed, wheel-only lock per env and platform
    uv run --frozen python -m plugin.tools_dev.oracle       # V1-V3 per instance, and its gold test
    uv run --frozen python -m plugin.tools_dev.make_catalog --provisional
    uv run --frozen python -m plugin.tools_dev.harness_runs # V4-V6: the gold through NanoAgent under seatbelt
    uv run --frozen python -m plugin.tools_dev.make_catalog # the final catalog, with fit tags

Everything it downloads or builds lives under BUILD (default ~/mochi-dev/runs/issue-repro/build)."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]  # the plugin folder
DATA = ROOT / "src" / "plugin" / "data"
BUILD = Path(os.environ.get("ISSUE_REPRO_BUILD", Path.home() / "mochi-dev" / "runs" / "issue-repro" / "build"))
FIT_FILE = BUILD / "harness" / "fit.json"  # the timing pass's seconds and load per instance: the fit tags
DATASET_FILE = Path(os.environ.get("SWEBENCH_VERIFIED", Path.home() / "mochi-dev" / "var" / "swebench_verified.json"))
NANOAGENT = Path(os.environ.get("NANOAGENT_HOME", Path.home() / "mochi-dev" / "rushlab" / "nanoagent"))
HARNESS = Path(os.environ.get("NANOAGENT_HARNESS", Path.home() / "mochi-dev" / "harness"))
PLATFORMS = {"macos-arm64": "aarch64-apple-darwin", "macos-x86_64": "x86_64-apple-darwin", "linux-x86_64": "x86_64-unknown-linux-gnu"}
NATIVE = "macos-arm64"
EXCLUDED_REPOS = {
    "astropy/astropy": "its repository builds C extensions, which these environments do not compile",
    "matplotlib/matplotlib": "its repository builds C extensions, which these environments do not compile",
    "scikit-learn/scikit-learn": "its repository builds C extensions, which these environments do not compile",
}
REASONS = {
    "c_extension": "its repository builds C extensions, which these environments do not compile",
    "no_recipe": "no environment recipe covers its repository version",
    "env_unbuildable": "its environment does not install from wheels on macOS and Linux",
    "too_large": "its repository archive is larger than this plugin accepts",
    "f2p_not_failing": "its upstream test does not fail on the buggy commit in this environment",
    "f2p_not_passing": "its upstream test does not pass with the upstream fix in this environment",
    "p2p_broken": "existing tests in the touched test files break in this environment",
    "flaky": "its upstream test gives different results from run to run",
    "names_unmapped": "its upstream test names could not be matched to tests in the repository",
    "gold_failed": "the upstream test could not be rewritten as an added test that passes every check",
    "too_slow": "set-up and judging take longer than a tool call allows",
    "dataset_mismatch": "the dataset server's copy differs from the published dataset",
    "error": "building its environment failed",
}


def load_dataset() -> list[dict]:
    return json.loads(DATASET_FILE.read_text(encoding="utf-8"))


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def read_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def uv() -> str:
    found = os.environ.get("UV") or str(Path.home() / "mochi-dev" / "bin" / "uv")
    return found if Path(found).exists() else "uv"


def sh(command: list[str], *, cwd: Path | None = None, env: dict | None = None, timeout: float = 600) -> subprocess.CompletedProcess:
    return subprocess.run([str(part) for part in command], cwd=str(cwd) if cwd else None, env=env, capture_output=True, text=True, timeout=timeout, check=False)


def log(message: str) -> None:
    print(f"[{time.strftime('%H:%M:%S')}] {message}", flush=True, file=sys.stderr)


def env_id(repo: str, version: str) -> str:
    return f"{repo}-{version}"
