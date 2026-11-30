"""The CPython an instance runs on: the plugin's own when the minor matches, else a pinned build checked by sha256."""

from __future__ import annotations

import hashlib
import io
import json
import sys
import tarfile
from pathlib import Path

import pytest

from plugin import catalog, pythons, upstream


def fake_build(minor: str) -> bytes:
    buffer = io.BytesIO()
    script = f"#!/bin/sh\nexec \"{sys.executable}\" \"$@\"\n".encode()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        info = tarfile.TarInfo(f"python/bin/python{minor}")
        info.size, info.mode = len(script), 0o755
        archive.addfile(info, io.BytesIO(script))
    return buffer.getvalue()


def use_data(tmp_path: Path, monkeypatch, minor: str, data: bytes, version: str) -> None:
    folder = tmp_path / "data"
    folder.mkdir()
    builds = {key: {"url": f"https://releases.astral.sh/x/cpython-{minor}-{key}.tar.gz", "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)} for key in ("macos-arm64", "macos-x86_64", "linux-x86_64")}
    (folder / "pythons.json").write_text(json.dumps({minor: {"version": version, "builds": builds}}))
    monkeypatch.setattr(catalog, "DATA_DIR", folder)
    catalog.reset()


def test_own_minor_is_the_plugins_python(tmp_path: Path) -> None:
    python, version = pythons.python_for(pythons.own_minor(), tmp_path)
    assert version == "{}.{}.{}".format(*sys.version_info[:3]) and Path(python).is_file()


def test_downloads_checks_and_unpacks_a_build(tmp_path: Path, monkeypatch) -> None:
    data = fake_build("3.7")
    use_data(tmp_path, monkeypatch, "3.7", data, "{}.{}.{}".format(*sys.version_info[:3]))
    monkeypatch.setattr(pythons, "platform_key", lambda: "macos-arm64")
    monkeypatch.setattr(upstream, "OPENER", lambda url, **options: upstream.Response(200, {}, data))
    python, _ = pythons.python_for("3.7", tmp_path / "base")
    assert python == tmp_path / "base" / "python-3.7" / "python" / "bin" / "python3.7"
    monkeypatch.setattr(upstream, "OPENER", lambda url, **options: pytest.fail("downloaded again"))
    assert pythons.python_for("3.7", tmp_path / "base")[0] == python  # kept for the process


def test_refuses_a_build_that_does_not_match_its_pin(tmp_path: Path, monkeypatch) -> None:
    use_data(tmp_path, monkeypatch, "3.7", fake_build("3.7"), "3.7.0")
    monkeypatch.setattr(pythons, "platform_key", lambda: "linux-x86_64")
    monkeypatch.setattr(upstream, "OPENER", lambda url, **options: upstream.Response(200, {}, b"something else"))
    with pytest.raises(RuntimeError, match="does not match the sha256 this plugin pinned"):
        pythons.python_for("3.7", tmp_path / "base")


def test_refuses_other_platforms(monkeypatch) -> None:
    monkeypatch.setattr(pythons.platform, "system", lambda: "Windows")
    monkeypatch.setattr(pythons.platform, "machine", lambda: "AMD64")
    with pytest.raises(RuntimeError, match="cover macOS .* and Linux x86-64; this machine is Windows AMD64"):
        pythons.platform_key()
