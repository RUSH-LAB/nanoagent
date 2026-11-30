"""The CPython an instance's tests run on. The plugin's own interpreter serves when its minor version
is the instance's; otherwise the python-build-standalone build recorded in ``data/pythons.json`` for
this platform is downloaded from releases.astral.sh, checked against its sha256 and unpacked into
the scratch folder. Nothing here installs into the machine: the scratch folder goes with the run."""

from __future__ import annotations

import hashlib
import io
import json
import platform
import shutil
import sys
import tarfile
from pathlib import Path

from plugin import catalog, upstream
from plugin.common import plugin_python, python_version, run

# (system, machine) -> the platform key data/pythons.json and data/envs.json use.
PLATFORMS = {
    ("darwin", "arm64"): "macos-arm64",
    ("darwin", "aarch64"): "macos-arm64",
    ("darwin", "x86_64"): "macos-x86_64",
    ("linux", "x86_64"): "linux-x86_64",
    ("linux", "amd64"): "linux-x86_64",
}
MARKER = ".nanoagent-python.json"
MAX_BUILD_BYTES = 64 << 20
# Development only (the build pipeline): keep the downloaded builds here and reuse them.
CACHE_DIR: Path | None = None


def platform_key() -> str:
    """This machine's platform key; a plain error on any machine the environments do not cover."""
    key = (platform.system().lower(), platform.machine().lower())
    if key not in PLATFORMS:
        raise RuntimeError(
            f"instance environments cover macOS (Apple silicon and Intel) and Linux x86-64; this machine is {platform.system()} {platform.machine()}"
        )
    return PLATFORMS[key]


def own_minor() -> str:
    return f"{sys.version_info.major}.{sys.version_info.minor}"


def build_bytes(build: dict, minor: str) -> bytes:
    cached = CACHE_DIR / Path(build["url"]).name.replace("%2B", "+") if CACHE_DIR else None
    if cached is not None and cached.is_file():
        data = cached.read_bytes()
        if hashlib.sha256(data).hexdigest() == build["sha256"]:
            return data
    data = upstream.get(build["url"], what=f"CPython {minor}", timeout=120.0, max_bytes=MAX_BUILD_BYTES).body
    if hashlib.sha256(data).hexdigest() != build["sha256"]:
        raise RuntimeError(f"the CPython {minor} build downloaded does not match the sha256 this plugin pinned")
    if cached is not None:
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_bytes(data)
    return data


def python_for(minor: str, base: Path) -> tuple[Path, str]:
    """The interpreter for CPython ``minor`` and its full version: this plugin's own, or the pinned
    build unpacked under ``base`` (kept for the rest of this process)."""
    if minor == own_minor():
        return plugin_python(), python_version()
    spec = catalog.pythons()[minor]
    build = spec["builds"][platform_key()]
    target = base / f"python-{minor}"
    executable = target / "python" / "bin" / f"python{minor}"
    marker = target / MARKER
    if executable.is_file() and marker.is_file():
        try:
            if json.loads(marker.read_text(encoding="utf-8")).get("sha256") == build["sha256"]:
                return executable, spec["version"]
        except ValueError:
            pass
    if target.exists():
        shutil.rmtree(target)
    data = build_bytes(build, minor)
    target.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        archive.extractall(target, filter="data")
    if not executable.is_file():
        raise RuntimeError(f"the CPython {minor} build has no bin/python{minor}")
    check = run([executable, "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"], cwd=target, env={"PATH": "/usr/bin:/bin"}, timeout=60)
    if check.exit_code or check.output.strip().splitlines()[-1:] != [spec["version"]]:
        raise RuntimeError(f"the CPython {minor} build does not run here: {check.output[-300:]}")
    marker.write_text(json.dumps({"sha256": build["sha256"], "version": spec["version"]}), encoding="utf-8")
    return executable, spec["version"]
