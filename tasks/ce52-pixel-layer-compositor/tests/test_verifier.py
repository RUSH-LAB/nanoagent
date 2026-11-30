import json
from copy import deepcopy

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import CanvasOutput, ComposeInput
from tests.helpers import TASK, TUTORIAL, save, start


def verdict(workspace, task, output, pin):
    return verifier.verify_task("compose-canvas", task, output, pin, str(workspace))


def test_known_correct_and_all_tool_hooks(tmp_path):
    task, pin, read = start(tmp_path)
    proposal, output = save(tmp_path, task, read, TUTORIAL)
    for name, given, made in [
        ("pin_canvas", task, pin),
        ("read_layers", task, read),
        ("save_canvas", proposal, output),
    ]:
        assert verifier.verify_input(name, given)["valid"]
        assert verifier.verify_output(name, given, made, str(tmp_path))["valid"]
    first = verdict(tmp_path, task, output, pin)
    assert first["valid"] and first["score"] == 1
    assert first == verdict(tmp_path, task, output, pin)


@pytest.mark.parametrize(
    "case,order,background,rows",
    [
        ("tutorial", "forward", ".", ["BBB.", "BRRR", "BRRR", "...."]),
        ("tutorial", "reverse", ".", ["BBB.", "BBBR", "BBBR", "...."]),
        ("tutorial", "forward", "Y", ["BBBY", "BRRR", "BRRR", "YYYY"]),
        ("clipping", "forward", ".", [".BBBY", "GBBBY", "GG..Y", "GG..Y"]),
        ("clipping", "reverse", ".", [".BBBY", "GGBBY", "GG..Y", "GG..Y"]),
        ("stacked", "forward", ".", ["RGGR", "BB.B", "RGGR"]),
        ("stacked", "forward", "Y", ["RGGR", "BB.B", "RGGR"]),
        ("stacked", "reverse", ".", ["RRRR", "RRRR", "RRRR"]),
        ("empty", "forward", ".", ["...", "..."]),
        ("empty", "reverse", "G", ["GGG", "GGG"]),
    ],
)
def test_hand_checked_boundaries(tmp_path, case, order, background, rows):
    task, pin, read = start(tmp_path, {"case_id": case, "order": order, "background": background})
    _, output = save(tmp_path, task, read, [list(row) for row in rows])
    assert verdict(tmp_path, task, output, pin)["valid"]


@pytest.mark.parametrize("case", ["tutorial", "clipping", "stacked", "empty"])
@pytest.mark.parametrize("order", ["forward", "reverse"])
@pytest.mark.parametrize("background", [".", "R", "G", "B", "Y"])
def test_all_supported_settings(tmp_path, case, order, background):
    task, pin, read = start(tmp_path, {"case_id": case, "order": order, "background": background})
    _, output = save(tmp_path, task, read)
    assert verdict(tmp_path, task, output, pin)["valid"]


@pytest.mark.parametrize("change", ["pixel", "height", "width", "ragged", "transposed", "reversed-order"])
def test_wrong_saved_grids(tmp_path, change):
    task, pin, read = start(tmp_path)
    grid = deepcopy(TUTORIAL)
    if change == "pixel":
        grid[0][0] = "R"
    elif change == "height":
        grid.pop()
    elif change == "width":
        grid = [row[:-1] for row in grid]
    elif change == "ragged":
        grid[0].pop()
    elif change == "transposed":
        grid = [list(row) for row in zip(*grid)]
    elif change == "reversed-order":
        grid = [list(row) for row in ["BBB.", "BBBR", "BBBR", "...."]]
    proposal, output = save(tmp_path, task, read, grid)
    assert verifier.verify_output("save_canvas", proposal, output, str(tmp_path))["valid"]
    assert not verdict(tmp_path, task, output, pin)["valid"]


@pytest.mark.parametrize("problem", ["missing", "malformed", "changed", "shape"])
def test_saved_artifact_problems(tmp_path, problem):
    task, pin, read = start(tmp_path)
    _, output = save(tmp_path, task, read)
    path = tmp_path / "canvases" / (read.run + ".json")
    if problem == "missing":
        path.unlink()
    elif problem == "malformed":
        path.write_text("{")
    elif problem == "shape":
        path.write_text("[]")
    else:
        data = plain_output(output)
        data["grid"][0][0] = "Y"
        path.write_text(json.dumps(data))
    assert not verdict(tmp_path, task, output, pin)["valid"]


@pytest.mark.parametrize("problem", ["missing", "malformed", "changed", "shape"])
def test_read_receipt_problems(tmp_path, problem):
    task, pin, read = start(tmp_path)
    _, output = save(tmp_path, task, read)
    path = tmp_path / "canvases" / (read.run + ".read.json")
    if problem == "missing":
        path.unlink()
    elif problem == "malformed":
        path.write_text("{")
    elif problem == "shape":
        path.write_text("[]")
    else:
        data = plain_output(read)
        data["layers"][0]["x1"] = 1
        path.write_text(json.dumps(data))
    assert not verdict(tmp_path, task, output, pin)["valid"]


@pytest.mark.parametrize("grid", [None, [], ["BBB"], [["Z"]], [[False]], [[0]], [[]]])
def test_malformed_grid(tmp_path, grid):
    task, pin, read = start(tmp_path)
    bad = {"run": read.run, "task": TASK, "grid": grid}
    assert not verifier.verify_input("save_canvas", bad)["valid"]
    assert not verdict(tmp_path, task, bad, pin)["valid"]


@pytest.mark.parametrize("pin", [None, {}, [], {"task": TASK, "scene": None, "prior_runs": []}])
def test_malformed_reference(tmp_path, pin):
    task, _, read = start(tmp_path)
    _, output = save(tmp_path, task, read)
    assert not verifier.verify_output("pin_canvas", task, pin, str(tmp_path))["valid"]
    assert not verdict(tmp_path, task, output, pin)["valid"]


def test_stale_runs_and_task_mismatch(tmp_path):
    task, pin, read = start(tmp_path)
    _, old = save(tmp_path, task, read)
    task2, pin2, read2 = start(tmp_path)
    _, new = save(tmp_path, task2, read2)
    assert read.run != read2.run
    assert verdict(tmp_path, task2, new, pin2)["valid"]
    assert not verdict(tmp_path, task2, old, pin2)["valid"]
    changed = build_output({**TASK, "order": "reverse"}, ComposeInput)
    assert not verdict(tmp_path, changed, old, pin)["valid"]


@pytest.mark.parametrize("bad", [None, {}, [], {**TASK, "order": "random"}, {**TASK, "background": "purple"}])
def test_bad_task_input(bad):
    assert not verifier.verify_input("read_layers", bad)["valid"]


def test_bad_reference_rectangles(tmp_path):
    task, pin, _read = start(tmp_path)
    for layers in [[None], [{}], [{"id": "x", "x": 0, "y": 0, "width": 0, "height": 1, "color": "R"}]]:
        bad = plain_output(pin)
        bad["scene"]["layers"] = layers
        assert not verifier.verify_output("pin_canvas", task, bad, str(tmp_path))["valid"]


def test_path_traversal_and_missing_fields(tmp_path):
    task, pin, read = start(tmp_path)
    _, output = save(tmp_path, task, read)
    for bad in [None, {}, [], {**plain_output(output), "run": "../outside"}]:
        assert not verdict(tmp_path, task, bad, pin)["valid"]


def test_contract_roundtrips():
    from slimconfig import output_schema

    from contract import TASKS, TOOLS

    for given, made in list(TOOLS.values()) + list(TASKS.values()):
        assert output_schema(given)["type"] == "object"
        assert output_schema(made)["type"] == "object"


def test_pinned_scene_and_prior_runs_validation(tmp_path):
    task, pin, read = start(tmp_path)
    for prior in [None, [None], ["bad"], ["a" * 32, "a" * 32]]:
        bad = plain_output(pin)
        bad["prior_runs"] = prior
        assert not verifier.verify_output("pin_canvas", task, bad, str(tmp_path))["valid"]
    bad = plain_output(pin)
    bad["scene"]["width"] = True
    assert not verifier.verify_output("pin_canvas", task, bad, str(tmp_path))["valid"]
    # A well-formed but wrong submitted task is also rejected.
    _, output = save(tmp_path, task, read)
    data = plain_output(output)
    data["task"]["background"] = "Y"
    (tmp_path / "canvases" / (read.run + ".json")).write_text(json.dumps(data))
    assert not verdict(tmp_path, task, build_output(data, CanvasOutput), pin)["valid"]
