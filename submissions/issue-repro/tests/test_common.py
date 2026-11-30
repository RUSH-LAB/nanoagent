from __future__ import annotations

import os
from pathlib import Path

import pytest

from plugin.common import clean_env, confine, is_protected, is_test_file_name, run, sha256_bytes, tree_hash


def test_confine_keeps_paths_inside_the_repository(tmp_path: Path) -> None:
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("")
    assert confine(tmp_path, "tests/test_a.py") == (tmp_path / "tests" / "test_a.py").resolve()
    assert confine(tmp_path, "") == tmp_path.resolve()
    outside = tmp_path.parent / "outside.txt"
    outside.write_text("x")
    (tmp_path / "link.txt").symlink_to(outside)
    for bad in ("/etc/passwd", "../x", "tests/../../x", "a\0b", ".git/config", ".venv/bin/python", ".judge/judgement.json", "link.txt"):
        with pytest.raises(ValueError):
            confine(tmp_path, bad)


def test_file_rules() -> None:
    assert is_test_file_name("test_x.py") and is_test_file_name("tests.py") and is_test_file_name("testing.py")
    assert not is_test_file_name("conftest.py") and not is_test_file_name("test_sqlite.py") and not is_test_file_name("helpers.py")
    assert is_protected("src/flask/app.py", ["tests"]) and is_protected("tests/conftest.py", ["tests"])
    assert not is_protected("tests/test_x.py", ["tests"]) and is_protected("tests2/test_x.py", ["tests"])


def test_tree_hash_is_order_free_and_marks_missing_files(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("a")
    (tmp_path / "b.txt").write_text("b")
    one = tree_hash(tmp_path, ["b.txt", "a.txt"])
    assert one == tree_hash(tmp_path, ["a.txt", "b.txt"])
    assert one != tree_hash(tmp_path, ["a.txt", "b.txt", "missing.txt"])
    (tmp_path / "a.txt").write_text("changed")
    assert one != tree_hash(tmp_path, ["a.txt", "b.txt"])
    assert sha256_bytes(b"") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def test_clean_env_inherits_nothing_risky(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("PYTHONPATH", "/nowhere")
    monkeypatch.setenv("PYTEST_ADDOPTS", "-x")
    monkeypatch.setenv("UV_OFFLINE", "1")
    monkeypatch.setenv("UV_NO_SYNC", "1")
    env = clean_env(tmp_path / "home")
    assert "PYTHONPATH" not in env and "PYTEST_ADDOPTS" not in env and "UV_OFFLINE" not in env and "UV_NO_SYNC" not in env
    assert env["TZ"] == "UTC" and env["PYTHONHASHSEED"] == "0" and env["HOME"] == str(tmp_path / "home")
    assert os.path.isdir(env["TMPDIR"])


def test_run_keeps_a_tail_and_kills_on_timeout(tmp_path: Path) -> None:
    env = clean_env(tmp_path / "home")
    result = run(["sh", "-c", "for i in 1 2 3 4 5; do echo line$i; done; exit 3"], cwd=tmp_path, env=env, timeout=10, tail=2)
    assert result.exit_code == 3 and result.output == "line4\nline5" and not result.timed_out
    result = run(["sh", "-c", "echo start; sleep 30; echo end"], cwd=tmp_path, env=env, timeout=1, tail=5)
    assert result.timed_out and "start" in result.output and "end" not in result.output and result.seconds < 5
