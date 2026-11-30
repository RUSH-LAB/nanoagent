import json
import random
from copy import deepcopy
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

from contract import ReplayInput, SaveInput
from plugin.common import task_dict
from plugin.pin_level import pin_level as pin_again
from plugin.save_replay import save_replay
from verifier import pin_level, read_level
from verifier import save_replay as save_hook
from verifier.checks import expected, grid_problem, report_problem, task_problem
from verifier.task import verify_task

from .helpers import TUTORIAL, save, solve, start

TUTORIAL_GRID = ["#######", "#SKDCE#", "#..#..#", "#C....#", "#######"]
BOUNDARY_GRID = ["S.K", ".D.", "C#E"]
DOORS_GRID = ["########", "#S.DD.E#", "#K.#K.C#", "#..C...#", "########"]


@pytest.mark.parametrize(
    "task,answer",
    [
        (
            TUTORIAL,
            {
                "x": 5,
                "y": 1,
                "keys": 0,
                "coins": 1,
                "escaped": True,
                "grid": ["#######", "#....E#", "#..#..#", "#C....#", "#######"],
                "invalid_actions": [],
            },
        ),
        (
            {"case_id": "tutorial", "actions": []},
            {
                "x": 1,
                "y": 1,
                "keys": 0,
                "coins": 0,
                "escaped": False,
                "grid": ["#######", "#.KDCE#", "#..#..#", "#C....#", "#######"],
                "invalid_actions": [],
            },
        ),
        (
            {"case_id": "tutorial", "actions": ["R", "L", "R"]},
            {
                "x": 2,
                "y": 1,
                "keys": 1,
                "coins": 0,
                "escaped": False,
                "grid": ["#######", "#..DCE#", "#..#..#", "#C....#", "#######"],
                "invalid_actions": [],
            },
        ),
        (
            {"case_id": "tutorial", "actions": ["R", "R", "L", "R"]},
            {
                "x": 3,
                "y": 1,
                "keys": 0,
                "coins": 0,
                "escaped": False,
                "grid": ["#######", "#...CE#", "#..#..#", "#C....#", "#######"],
                "invalid_actions": [],
            },
        ),
        (
            {"case_id": "doors", "actions": ["R", "R"]},
            {
                "x": 2,
                "y": 1,
                "keys": 0,
                "coins": 0,
                "escaped": False,
                "grid": ["########", "#..DD.E#", "#K.#K.C#", "#..C...#", "########"],
                "invalid_actions": [1],
            },
        ),
        (
            {"case_id": "boundary", "actions": ["D", "D", "U", "D"]},
            {
                "x": 0,
                "y": 2,
                "keys": 0,
                "coins": 1,
                "escaped": False,
                "grid": ["..K", ".D.", ".#E"],
                "invalid_actions": [],
            },
        ),
        (
            {"case_id": "boundary", "actions": ["U", "L", "W", "R", "D", "R", "U", "L", "D", "D", "R", "D", "W"]},
            {
                "x": 2,
                "y": 2,
                "keys": 0,
                "coins": 0,
                "escaped": True,
                "grid": ["...", "...", "C#E"],
                "invalid_actions": [0, 1, 4, 6, 9, 12],
            },
        ),
        (
            {"case_id": "doors", "actions": ["D", "D", "R", "R", "R", "U", "U", "L", "R", "R", "R"]},
            {
                "x": 6,
                "y": 1,
                "keys": 0,
                "coins": 1,
                "escaped": True,
                "grid": ["########", "#.....E#", "#..#..C#", "#......#", "########"],
                "invalid_actions": [],
            },
        ),
        (
            {"case_id": "tutorial", "actions": ["R", "R", "R", "R", "L", "W", "R"]},
            {
                "x": 5,
                "y": 1,
                "keys": 0,
                "coins": 1,
                "escaped": True,
                "grid": ["#######", "#....E#", "#..#..#", "#C....#", "#######"],
                "invalid_actions": [4, 5, 6],
            },
        ),
    ],
)
def test_handwritten_states(tmp_path, task, answer):
    args, pin, read = start(tmp_path, task)
    given, output = save(tmp_path, args, read, answer)
    assert solve(task, read.grid) == answer
    assert expected(task, read.grid) == answer
    assert verify_task(args, output, pin, tmp_path)["valid"]
    for hook, value, made in [(pin_level, args, pin), (read_level, args, read), (save_hook, given, output)]:
        assert hook.verify_input(value)["valid"]
        assert hook.verify_output(value, made, tmp_path)["valid"]


@pytest.mark.parametrize("case_id", ["tutorial", "doors", "boundary"])
def test_fixture_identity(tmp_path, case_id):
    grids = {"tutorial": TUTORIAL_GRID, "doors": DOORS_GRID, "boundary": BOUNDARY_GRID}
    _, _, read = start(tmp_path, {"case_id": case_id, "actions": []})
    assert read.grid == grids[case_id]


@pytest.mark.parametrize("case_id", ["tutorial", "doors", "boundary"])
def test_fixed_seed_sequences(tmp_path, case_id):
    rng = random.Random(580)
    for i in range(80):
        task = {
            "case_id": case_id,
            "actions": [rng.choice(["U", "D", "L", "R", "W"]) for _ in range(rng.randrange(25))],
        }
        workspace = tmp_path / str(i)
        args, pin, read = start(workspace, task)
        answer = solve(task, read.grid)
        assert expected(task, read.grid) == answer
        _, output = save(workspace, args, read, answer)
        assert verify_task(args, output, pin, workspace)["valid"]


@pytest.mark.parametrize("case_id", ["tutorial", "doors", "boundary"])
def test_twenty_four_waits(tmp_path, case_id):
    task = {"case_id": case_id, "actions": ["W"] * 24}
    args, pin, read = start(tmp_path, task)
    _, output = save(tmp_path, args, read)
    assert output.invalid_actions == []
    assert output.keys == output.coins == 0 and not output.escaped
    assert verify_task(args, output, pin, tmp_path)["valid"]


@pytest.mark.parametrize(
    "task",
    [
        None,
        [],
        {},
        "x",
        {"case_id": "nope", "actions": []},
        {"case_id": [], "actions": []},
        {"case_id": "tutorial", "actions": None},
        {"case_id": "tutorial", "actions": "R"},
        {"case_id": "tutorial", "actions": ["R"] * 25},
        *[{"case_id": "tutorial", "actions": [action]} for action in [None, True, 1, [], {}, "r", "jump"]],
        {"case_id": "tutorial", "actions": [], "extra": 1},
    ],
)
def test_bad_tasks(task):
    assert task_problem(task)
    assert not pin_level.verify_input(task)["valid"]


@pytest.mark.parametrize(
    "grid",
    [
        None,
        [],
        [""],
        ["S.E", ".."],
        ["S.E", "...", "...", "...", "...", "...", "..."],
        ["S.......E"],
        ["SE?"],
        ["S.."],
        ["SSEE"],
        [None],
        [[1]],
    ],
)
def test_malformed_original_grid(grid, tmp_path):
    assert grid_problem(grid, True)
    assert not pin_level.verify_output(TUTORIAL, {"task": TUTORIAL, "grid": grid, "prior_runs": []}, tmp_path)["valid"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("run", "../outside"),
        ("run", None),
        ("task", {}),
        ("x", True),
        ("y", False),
        ("x", -1),
        ("x", 7),
        ("y", 5),
        ("keys", -1),
        ("keys", True),
        ("coins", 1.0),
        ("escaped", 1),
        ("grid", None),
        ("grid", []),
        ("grid", ["S.E"]),
        ("grid", [".E", "."]),
        ("grid", ["..."]),
        ("invalid_actions", None),
        ("invalid_actions", [True]),
        ("invalid_actions", [-1]),
        ("invalid_actions", [4]),
        ("invalid_actions", [1, 1]),
        ("invalid_actions", [2, 1]),
    ],
)
def test_malformed_report(tmp_path, field, value):
    args, pin, read = start(tmp_path)
    _, output = save(tmp_path, args, read)
    report = plain_output(output)
    report[field] = value
    assert report_problem(report)
    assert not verify_task(args, report, pin, tmp_path)["valid"]


@pytest.mark.parametrize(
    "field,value",
    [
        ("x", 4),
        ("y", 2),
        ("keys", 1),
        ("coins", 0),
        ("escaped", False),
        ("invalid_actions", [0]),
        ("grid", ["#######", "#.KDCE#", "#..#..#", "#C....#", "#######"]),
    ],
)
def test_wrong_but_saved_state(tmp_path, field, value):
    args, pin, read = start(tmp_path)
    answer = solve(TUTORIAL, read.grid)
    answer[field] = value
    proposal, output = save(tmp_path, args, read, answer)
    assert plain_output(proposal) == plain_output(output)
    assert save_hook.verify_output(proposal, output, tmp_path)["valid"]
    assert not verify_task(args, output, pin, tmp_path)["valid"]


@pytest.mark.parametrize(
    "kind,damage",
    [
        ("report", "missing"),
        ("report", "broken"),
        ("report", "wrong"),
        ("report", "bool"),
        ("receipt", "missing"),
        ("receipt", "broken"),
        ("receipt", "wrong"),
    ],
)
def test_workspace_tampering(tmp_path, kind, damage):
    args, pin, read = start(tmp_path)
    _, output = save(tmp_path, args, read)
    path = tmp_path / "replays" / (read.run + (".json" if kind == "report" else ".read.json"))
    if damage == "missing":
        path.unlink()
    elif damage == "broken":
        path.write_text("{broken")
    else:
        data = json.loads(path.read_text())
        if damage == "bool":
            data["coins"] = True
        elif kind == "report":
            data["coins"] = 2
        else:
            data["grid"][1] = "#.....#"
        path.write_text(json.dumps(data))
    assert not verify_task(args, output, pin, tmp_path)["valid"]


@pytest.mark.parametrize("bad", [None, [], {}, "bad", 42])
def test_malformed_hook_values(tmp_path, bad):
    args, pin, read = start(tmp_path)
    given, output = save(tmp_path, args, read)
    assert not verify_task(args, bad, pin, tmp_path)["valid"]
    assert not verify_task(args, output, bad, tmp_path)["valid"]
    assert not pin_level.verify_output(args, bad, tmp_path)["valid"]
    assert not read_level.verify_output(args, bad, tmp_path)["valid"]
    assert not save_hook.verify_output(given, bad, tmp_path)["valid"]


def test_prior_run_rejected(tmp_path):
    args, pin, read = start(tmp_path)
    _, output = save(tmp_path, args, read)
    later_pin = pin_again(args, tmp_path)
    assert read.run in later_pin.prior_runs
    assert not verify_task(args, output, later_pin, tmp_path)["valid"]
    assert verify_task(args, output, pin, tmp_path)["valid"]


def test_task_binding_and_changed_output(tmp_path):
    args, pin, read = start(tmp_path)
    given, output = save(tmp_path, args, read)
    altered = plain_output(given)
    altered["task"]["actions"] = []
    with pytest.raises(ValueError, match="different task"):
        save_replay(build_output(altered, SaveInput), tmp_path)
    other = deepcopy(plain_output(output))
    other["x"] = 4
    assert not save_hook.verify_output(given, other, tmp_path)["valid"]
    assert not verify_task({"case_id": "boundary", "actions": []}, output, pin, tmp_path)["valid"]


def test_read_does_not_simulate(tmp_path):
    task = {"case_id": "boundary", "actions": ["R", "R", "D", "D"]}
    args, pin, read = start(tmp_path, task)
    assert plain_output(read) == {"run": read.run, "task": task, "grid": BOUNDARY_GRID}
    assert pin.grid == BOUNDARY_GRID
    assert read_level.verify_output(args, read, tmp_path)["valid"]


def test_tool_input_limit():
    value = build_output({"case_id": "tutorial", "actions": ["W"] * 25}, ReplayInput)
    with pytest.raises(ValueError):
        task_dict(value)


def test_tools_do_not_import_oracle():
    root = Path(__file__).parents[1] / "src" / "plugin"
    for path in root.glob("*.py"):
        if path.name != "smoke.py":
            assert "verifier" not in path.read_text()
