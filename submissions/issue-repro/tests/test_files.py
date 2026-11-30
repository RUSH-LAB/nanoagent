from __future__ import annotations

from pathlib import Path

import pytest
from synthetic import make_instance

from contract import ListFilesInput, ReadFileInput, RunTestsInput, SearchInput, WriteMode, WriteTestInput
from plugin.files import list_files, read_file, search, write_test
from plugin.testing import run_tests


def test_lists_reads_and_searches_the_repository(tmp_path: Path, monkeypatch) -> None:
    workspace, _, _ = make_instance(tmp_path, monkeypatch)
    listed = list_files(ListFilesInput(path="", max_entries=10), workspace)
    assert [entry.name for entry in listed.entries] == ["calc/", "tests/", "README.md"]
    assert listed.entries[0].kind == "dir" and listed.entries[2].kind == "file" and not listed.truncated
    short = list_files(ListFilesInput(path="tests", max_entries=1), workspace)
    assert short.truncated and short.total == 3 and len(short.entries) == 1
    read = read_file(ReadFileInput(path="calc/__init__.py", start_line=4, max_lines=2), workspace)
    assert read.content == "def add(a, b):\n    return a - b  # the bug" and read.start_line == 4 and read.end_line == 5
    assert read.total_lines == 9 and read.truncated
    found = search(SearchInput(pattern=r"def (add|mul)", glob="*.py", max_hits=10), workspace)
    assert [(hit.path, hit.line) for hit in found.hits] == [("calc/__init__.py", 4), ("calc/__init__.py", 8)]
    assert found.total == 2 and not found.truncated
    capped = search(SearchInput(pattern="a", glob="*", max_hits=1), workspace)
    assert len(capped.hits) == 1 and capped.truncated and capped.total > 1


def test_read_file_stays_under_8_kb(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, _ = make_instance(tmp_path, monkeypatch)
    (layout.repo / "tests" / "test_big.py").write_text("".join(f"# {index:03d} " + "x" * 90 + "\n" for index in range(300)))
    read = read_file(ReadFileInput(path="tests/test_big.py", start_line=1, max_lines=200), workspace)
    assert len(read.content.encode()) <= 8192 and read.truncated and 80 <= read.end_line < 200 and read.total_lines == 300
    assert read.content.splitlines()[-1].startswith(f"# {read.end_line - 1:03d}")


def test_refuses_paths_outside_or_in_tool_folders(tmp_path: Path, monkeypatch) -> None:
    workspace, _, _ = make_instance(tmp_path, monkeypatch)
    for bad in ("../.judge/tracked.txt", ".git/HEAD", "/etc/passwd", ".judge/x"):
        with pytest.raises(ValueError):
            read_file(ReadFileInput(path=bad, start_line=1, max_lines=5), workspace)
    with pytest.raises(FileNotFoundError):
        read_file(ReadFileInput(path="nope.py", start_line=1, max_lines=5), workspace)
    with pytest.raises(ValueError):
        search(SearchInput(pattern="(", glob="*.py", max_hits=5), workspace)


def test_write_test_follows_the_test_file_rules(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, _ = make_instance(tmp_path, monkeypatch)
    repo = layout.repo
    made = write_test(WriteTestInput(path="tests/test_new.py", mode=WriteMode.CREATE, content="def test_x():\n    assert True\n", run=False), workspace)
    assert made.created and made.bytes == 30 and (repo / "tests" / "test_new.py").is_file()
    with pytest.raises(FileExistsError):
        write_test(WriteTestInput(path="tests/test_new.py", mode=WriteMode.CREATE, content="x", run=False), workspace)
    appended = write_test(WriteTestInput(path="tests/test_new.py", mode=WriteMode.APPEND, content="\ndef test_y():\n    assert True\n", run=False), workspace)
    assert not appended.created and (repo / "tests" / "test_new.py").read_text().count("def test_") == 2
    replaced = write_test(WriteTestInput(path="tests/test_new.py", mode=WriteMode.REPLACE, content="# empty\n", run=False), workspace)
    assert replaced.bytes == 8
    for bad, message in (
        ("tests/conftest.py", "may not be written"),
        ("tests/__init__.py", "may not be written"),
        ("tests/pytest.ini", "a test file is a .py file"),
        ("tests/helpers.py", "named test"),
        ("calc/test_evil.py", "inside the test folders"),
        ("test_root.py", "inside the test folders"),
        ("tests/sub/test_x.py", "folder does not exist"),
        ("../test_x.py", "may not use"),
    ):
        with pytest.raises((ValueError, FileNotFoundError), match=message):
            write_test(WriteTestInput(path=bad, mode=WriteMode.REPLACE, content="x", run=False), workspace)
    with pytest.raises(ValueError, match="64 KB"):
        write_test(WriteTestInput(path="tests/test_big.py", mode=WriteMode.CREATE, content="#" * 70000, run=False), workspace)
    with pytest.raises(FileNotFoundError):
        write_test(WriteTestInput(path="tests/test_missing.py", mode=WriteMode.APPEND, content="x", run=False), workspace)


def test_write_test_lists_and_runs_the_new_tests(tmp_path: Path, monkeypatch) -> None:
    workspace, _, _ = make_instance(tmp_path, monkeypatch)
    made = write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content="\n\ndef test_add_sums():\n    assert add(2, 3) == 5\n", run=True), workspace)
    assert made.tests == ["tests/test_calc.py::test_add_sums"]
    assert made.run is not None and made.run.failed == 1 and made.run.failed_tests == ["tests/test_calc.py::test_add_sums"]
    assert "assert -1 == 5" in made.run.tail and str(tmp_path) not in made.run.tail
    assert made.not_collected == [] and made.run.restored == []


def test_runs_put_back_what_a_test_changes_in_the_code(tmp_path: Path, monkeypatch) -> None:
    workspace, layout, _ = make_instance(tmp_path, monkeypatch)
    edits = (
        "\n\ndef test_edits():\n    import pathlib\n    root = pathlib.Path(__file__).resolve().parents[1]\n"
        "    (root / 'calc' / '__init__.py').write_text('broken')\n    (root / 'calc' / 'new.py').write_text('x = 1')\n"
    )
    made = write_test(WriteTestInput(path="tests/test_calc.py", mode=WriteMode.APPEND, content=edits, run=True), workspace)
    assert made.run is not None and made.run.restored == ["calc/__init__.py", "calc/new.py"]
    assert (layout.repo / "calc" / "__init__.py").read_text().startswith('\"\"\"A tiny calculator') and not (layout.repo / "calc" / "new.py").exists()
    ran = run_tests(RunTestsInput(tests=["tests/test_calc.py::test_edits"], max_lines=10), workspace)
    assert ran.restored == ["calc/__init__.py", "calc/new.py"] and not (layout.repo / "calc" / "new.py").exists()


def test_the_repositorys_own_test_globs(tmp_path: Path, monkeypatch) -> None:
    from plugin.files import test_path_problem

    assert test_path_problem("testing/python/metafunc.py", ("testing",), ("testing/python/*.py",)) is None
    assert "named test" in test_path_problem("testing/python/metafunc.py", ("testing",), ())
    assert "may not be written" in test_path_problem("testing/python/conftest.py", ("testing",), ("testing/python/*.py",))
