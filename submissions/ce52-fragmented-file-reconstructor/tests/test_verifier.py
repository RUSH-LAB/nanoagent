import json
import random
from itertools import permutations
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

from contract import ReconstructInput, SaveInput
from plugin.common import task_dict
from plugin.save_reconstruction import save_reconstruction
from verifier import pin_fragments, read_fragments
from verifier import save_reconstruction as save_verifier
from verifier.checks import expected, report_problem, task_problem
from verifier.task import verify_task

from .helpers import CONFLICT, GAPS, TUTORIAL, save, solve, start


def verdict(workspace, task=None):
    value, pin, read = start(workspace, task)
    proposal, output = save(workspace, value, read)
    return value, pin, read, proposal, output


@pytest.mark.parametrize(
    "task,answer",
    [
        (TUTORIAL, {"status": "complete", "cells": [65, 66, 67, 68, 69, 70], "missing": [], "conflicts": []}),
        (
            GAPS,
            {
                "status": "incomplete",
                "cells": [0, 1, -1, -1, -1, -1, 254, 255],
                "missing": [{"start": 2, "end": 6}],
                "conflicts": [],
            },
        ),
        (
            CONFLICT,
            {
                "status": "conflict",
                "cells": [16, 17, -2, 19, -1, -1],
                "missing": [{"start": 4, "end": 6}],
                "conflicts": [{"start": 2, "end": 3}],
            },
        ),
        ({"size": 0, "fragments": []}, {"status": "complete", "cells": [], "missing": [], "conflicts": []}),
        (
            {"size": 3, "fragments": []},
            {"status": "incomplete", "cells": [-1, -1, -1], "missing": [{"start": 0, "end": 3}], "conflicts": []},
        ),
        (
            {"size": 2, "fragments": [{"id": "bytes", "offset": 0, "data_hex": "00FF"}]},
            {"status": "complete", "cells": [0, 255], "missing": [], "conflicts": []},
        ),
    ],
)
def test_handwritten_cases(tmp_path, task, answer):
    value, pin, read = start(tmp_path, task)
    given, output = save(tmp_path, value, read, answer)
    assert expected(task) == answer
    assert verify_task(value, output, pin, tmp_path)["valid"]
    for hook, args, made in [
        (pin_fragments, value, pin),
        (read_fragments, value, read),
        (save_verifier, given, output),
    ]:
        assert hook.verify_input(args)["valid"]
        assert hook.verify_output(args, made, tmp_path)["valid"]
    binary = tmp_path / "reconstructions" / (read.run + ".bin")
    assert binary.exists() == (answer["status"] == "complete")
    if binary.exists():
        assert binary.read_bytes() == bytes(answer["cells"])


def test_agreement_not_majority(tmp_path):
    task = {
        "size": 4,
        "fragments": [
            {"id": "base", "offset": 0, "data_hex": "11223344"},
            {"id": "bad", "offset": 1, "data_hex": "ff"},
            {"id": "agree1", "offset": 1, "data_hex": "22"},
            {"id": "agree2", "offset": 1, "data_hex": "22"},
        ],
    }
    answer = {"status": "conflict", "cells": [17, -2, 51, 68], "missing": [], "conflicts": [{"start": 1, "end": 2}]}
    for index, frags in enumerate(permutations(task["fragments"])):
        variant = {**task, "fragments": list(frags)}
        value, pin, read = start(tmp_path / str(index), variant)
        _, output = save(tmp_path / str(index), value, read, answer)
        assert verify_task(value, output, pin, tmp_path / str(index))["valid"]


def test_ranges_alternate_and_coalesce(tmp_path):
    task = {
        "size": 8,
        "fragments": [
            {"id": "a", "offset": 1, "data_hex": "000100010001"},
            {"id": "b", "offset": 1, "data_hex": "ff0100ffff01"},
        ],
    }
    answer = {
        "status": "conflict",
        "cells": [-1, -2, 1, 0, -2, -2, 1, -1],
        "missing": [{"start": 0, "end": 1}, {"start": 7, "end": 8}],
        "conflicts": [{"start": 1, "end": 2}, {"start": 4, "end": 6}],
    }
    value, pin, read = start(tmp_path, task)
    _, output = save(tmp_path, value, read, answer)
    assert expected(task) == answer
    assert verify_task(value, output, pin, tmp_path)["valid"]


def test_seeded_varied_tasks(tmp_path):
    rng = random.Random(580)
    for index in range(80):
        size = rng.randrange(25)
        task = {"size": size, "fragments": []}
        for i in range(rng.randrange(9)):
            offset = rng.randrange(size + 1)
            data = bytes(rng.randrange(256) for _ in range(rng.randrange(min(16, size - offset) + 1)))
            task["fragments"].append({"id": str(i), "offset": offset, "data_hex": data.hex()})
        workspace = tmp_path / str(index)
        value, pin, read = start(workspace, task)
        answer = solve(task)
        assert expected(task) == answer
        _, output = save(workspace, value, read, answer)
        assert verify_task(value, output, pin, workspace)["valid"]


def test_full_boundary(tmp_path):
    task = {
        "size": 24,
        "fragments": [
            {"id": "head", "offset": 0, "data_hex": bytes(range(16)).hex()},
            {"id": "tail", "offset": 16, "data_hex": bytes(range(16, 24)).hex()},
        ],
    }
    value, pin, read, _, output = verdict(tmp_path, task)
    assert verify_task(value, output, pin, tmp_path)["valid"]
    assert (tmp_path / "reconstructions" / (read.run + ".bin")).read_bytes() == bytes(range(24))


def test_empty_fragment_and_exact_unicode_labels(tmp_path):
    task = {
        "size": 1,
        "fragments": [{"id": "  章 一  ", "offset": 1, "data_hex": ""}, {"id": "first", "offset": 0, "data_hex": "ab"}],
    }
    value, pin, read, _, output = verdict(tmp_path, task)
    assert plain_output(read)["task"] == task
    assert verify_task(value, output, pin, tmp_path)["valid"]


@pytest.mark.parametrize(
    "task",
    [
        None,
        [],
        {},
        {"size": True, "fragments": []},
        {"size": 25, "fragments": []},
        {"size": -1, "fragments": []},
        {"size": 0, "fragments": None},
        {"size": 1, "fragments": [None]},
        {"size": 1, "fragments": [{"id": "a", "offset": 0}]},
        {"size": 1, "fragments": [{"id": "", "offset": 0, "data_hex": "00"}]},
        {"size": 1, "fragments": [{"id": "x" * 41, "offset": 0, "data_hex": "00"}]},
        {"size": 1, "fragments": [{"id": [], "offset": 0, "data_hex": "00"}]},
        {"size": 1, "fragments": [{"id": "a", "offset": True, "data_hex": ""}]},
        {"size": 1, "fragments": [{"id": "a", "offset": -1, "data_hex": ""}]},
        {"size": 1, "fragments": [{"id": "a", "offset": 2, "data_hex": ""}]},
        {"size": 1, "fragments": [{"id": "a", "offset": 1, "data_hex": "00"}]},
        *[
            {"size": 24, "fragments": [{"id": "a", "offset": 0, "data_hex": text}]}
            for text in ["f", "0g", "00 ff", "aa" * 17, None]
        ],
        {"size": 0, "fragments": [{"id": "same", "offset": 0, "data_hex": ""}] * 2},
        {"size": 0, "fragments": [{"id": str(i), "offset": 0, "data_hex": ""} for i in range(9)]},
    ],
)
def test_malformed_task_rejected(task):
    assert task_problem(task)
    assert not pin_fragments.verify_input(task)["valid"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("run", "../outside"),
        ("run", None),
        ("status", "ok"),
        ("cells", None),
        ("cells", [True] * 6),
        ("cells", [256] * 6),
        ("cells", [-3] * 6),
        ("cells", [0] * 5),
        ("missing", None),
        ("missing", [{"start": 0, "end": 0}]),
        ("missing", [{"start": False, "end": 1}]),
        ("missing", [{"start": 0, "end": 7}]),
        ("missing", [{"start": 0}]),
        ("missing", [{"start": 0, "end": 1}, {"start": 1, "end": 2}]),
        ("conflicts", [None]),
        ("task", {}),
    ],
)
def test_malformed_output_rejected(tmp_path, field, value):
    args, pin, _, _, output = verdict(tmp_path)
    report = plain_output(output)
    report[field] = value
    assert report_problem(report)
    assert not verify_task(args, report, pin, tmp_path)["valid"]


@pytest.mark.parametrize("bad", [None, [], {}, "text", 1])
def test_malformed_top_level_hooks(tmp_path, bad):
    args, pin, _read, given, output = verdict(tmp_path)
    assert not verify_task(args, bad, pin, tmp_path)["valid"]
    assert not verify_task(args, output, bad, tmp_path)["valid"]
    assert not pin_fragments.verify_output(args, bad, tmp_path)["valid"]
    assert not read_fragments.verify_output(args, bad, tmp_path)["valid"]
    assert not save_verifier.verify_output(given, bad, tmp_path)["valid"]


@pytest.mark.parametrize(
    "file_kind,damage",
    [
        ("report", "delete"),
        ("report", "broken"),
        ("report", "wrong"),
        ("report", "bool"),
        ("receipt", "delete"),
        ("receipt", "broken"),
        ("receipt", "wrong"),
        ("binary", "delete"),
        ("binary", "wrong"),
    ],
)
def test_artifact_tampering(tmp_path, file_kind, damage):
    args, pin, read, _, output = verdict(tmp_path)
    suffix = {"report": ".json", "receipt": ".read.json", "binary": ".bin"}[file_kind]
    path = tmp_path / "reconstructions" / (read.run + suffix)
    if damage == "delete":
        path.unlink()
    elif damage == "broken":
        path.write_text("{broken")
    elif damage == "bool":
        changed = plain_output(output)
        changed["cells"][0] = True
        path.write_text(json.dumps(changed))
    else:
        path.write_bytes(b"not the original")
    assert not verify_task(args, output, pin, tmp_path)["valid"]


@pytest.mark.parametrize("change", ["byte", "status", "missing", "conflicts"])
def test_wrong_but_saved_answer(tmp_path, change):
    task = GAPS if change == "missing" else CONFLICT if change in ("status", "conflicts") else TUTORIAL
    args, pin, read = start(tmp_path, task)
    answer = solve(task)
    if change == "byte":
        answer["cells"][0] = 99
    elif change == "status":
        answer["status"] = "incomplete"
    else:
        answer[change] = []
    _, output = save(tmp_path, args, read, answer)
    assert not verify_task(args, output, pin, tmp_path)["valid"]


def test_binary_with_failure_report_rejected(tmp_path):
    args, pin, read, _, output = verdict(tmp_path, CONFLICT)
    (tmp_path / "reconstructions" / (read.run + ".bin")).write_bytes(b"guessed")
    assert not verify_task(args, output, pin, tmp_path)["valid"]


def test_prior_run_and_run_task_binding(tmp_path):
    args, _pin, _read, given, output = verdict(tmp_path)
    later = pin_fragments  # verifier hook remains separate from production
    assert later.verify_input(args)["valid"]
    from plugin.pin_fragments import pin_fragments as pin_again

    assert not verify_task(args, output, pin_again(args, tmp_path), tmp_path)["valid"]
    changed = plain_output(given)
    changed["task"]["size"] = 7
    with pytest.raises(ValueError, match="different task"):
        save_reconstruction(build_output(changed, SaveInput), tmp_path)


def test_save_does_not_repair_wrong_bytes(tmp_path):
    args, pin, read = start(tmp_path)
    answer = solve(TUTORIAL)
    answer["cells"] = [0] * 6
    proposal, output = save(tmp_path, args, read, answer)
    assert plain_output(proposal) == plain_output(output)
    assert (tmp_path / "reconstructions" / (read.run + ".bin")).read_bytes() == b"\0" * 6
    assert not verify_task(args, output, pin, tmp_path)["valid"]


def test_tools_do_not_import_verifier():
    source = Path(__file__).parents[1] / "src" / "plugin"
    for path in source.glob("*.py"):
        if path.name != "smoke.py":
            assert "verifier" not in path.read_text()


def test_production_rejects_out_of_range_size():
    value = build_output({"size": 25, "fragments": []}, ReconstructInput)
    with pytest.raises(ValueError):
        task_dict(value)
