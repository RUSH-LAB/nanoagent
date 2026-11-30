import json
from copy import deepcopy

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import BookletInput
from tests.helpers import EIGHT, TASK, assign, save, start


def verdict(workspace, task, output, pin):
    return verifier.verify_task("impose-booklet", task, output, pin, str(workspace))


def test_known_eight_page_plan_and_tool_hooks(tmp_path):
    task, pin, read = start(tmp_path)
    given, output = save(tmp_path, task, read, EIGHT)
    for name, value, made in [
        ("pin_document", task, pin),
        ("read_layout", task, read),
        ("save_booklet", given, output),
    ]:
        assert verifier.verify_input(name, value)["valid"]
        assert verifier.verify_output(name, value, made, str(tmp_path))["valid"]
    first = verdict(tmp_path, task, output, pin)
    assert first["valid"] and first["score"] == 1
    assert first == verdict(tmp_path, task, output, pin)


@pytest.mark.parametrize(
    "pages,expected",
    [
        ([], []),
        (
            ["only"],
            [
                {
                    "sheet": 1,
                    "front_left": "__BLANK__",
                    "front_right": "only",
                    "back_left": "__BLANK__",
                    "back_right": "__BLANK__",
                }
            ],
        ),
        (
            ["a", "b", "c", "d"],
            [{"sheet": 1, "front_left": "d", "front_right": "a", "back_left": "b", "back_right": "c"}],
        ),
        (
            ["a", "b", "c", "d", "e", "f"],
            [
                {
                    "sheet": 1,
                    "front_left": "__BLANK__",
                    "front_right": "a",
                    "back_left": "b",
                    "back_right": "__BLANK__",
                },
                {"sheet": 2, "front_left": "f", "front_right": "c", "back_left": "d", "back_right": "e"},
            ],
        ),
        (
            ["Cover", "章 一", "  kept spaces  ", "back"],
            [
                {
                    "sheet": 1,
                    "front_left": "back",
                    "front_right": "Cover",
                    "back_left": "章 一",
                    "back_right": "  kept spaces  ",
                },
            ],
        ),
    ],
)
def test_handwritten_boundary_plans(tmp_path, pages, expected):
    task, pin, read = start(tmp_path, {"pages": pages})
    _, output = save(tmp_path, task, read, expected)
    assert verdict(tmp_path, task, output, pin)["valid"]


@pytest.mark.parametrize("count", range(33))
def test_every_supported_page_count(tmp_path, count):
    pages = ["page-" + str(i) for i in range(count)]
    task, pin, read = start(tmp_path, {"pages": pages})
    assert read.sheet_count == (count + 3) // 4
    assert read.padded_pages[:count] == pages
    assert read.padded_pages[count:] == ["__BLANK__"] * (-count % 4)
    _, output = save(tmp_path, task, read)
    assert verdict(tmp_path, task, output, pin)["valid"]
    records = plain_output(output)["sheets"]
    all_ids = [sheet[field] for sheet in records for field in ["front_left", "front_right", "back_left", "back_right"]]
    assert sorted(x for x in all_ids if x != "__BLANK__") == sorted(pages)
    assert len(all_ids) == ((count + 3) // 4) * 4
    assert all_ids.count("__BLANK__") == len(all_ids) - count


@pytest.mark.parametrize("change", ["swap", "missing", "extra", "reorder", "sheet", "duplicate", "unknown", "blank"])
def test_wrong_assignments_saved_unchanged_and_rejected(tmp_path, change):
    task, pin, read = start(tmp_path)
    sheets = deepcopy(EIGHT)
    if change == "swap":
        sheets[0]["front_left"], sheets[0]["front_right"] = sheets[0]["front_right"], sheets[0]["front_left"]
    elif change == "missing":
        sheets.pop()
    elif change == "extra":
        sheets.append(deepcopy(sheets[0]))
    elif change == "reorder":
        sheets.reverse()
    elif change == "sheet":
        sheets[0]["sheet"] = 2
    elif change == "duplicate":
        sheets[0]["front_left"] = "p1"
    elif change == "unknown":
        sheets[0]["back_left"] = "not-a-page"
    elif change == "blank":
        sheets[0]["front_left"] = "__BLANK__"
    given, output = save(tmp_path, task, read, sheets)
    assert verifier.verify_output("save_booklet", given, output, str(tmp_path))["valid"]
    assert not verdict(tmp_path, task, output, pin)["valid"]


@pytest.mark.parametrize("kind", ["report", "receipt"])
@pytest.mark.parametrize("problem", ["missing", "malformed", "shape", "changed"])
def test_workspace_file_failures(tmp_path, kind, problem):
    task, pin, read = start(tmp_path)
    _, output = save(tmp_path, task, read)
    suffix = ".json" if kind == "report" else ".read.json"
    path = tmp_path / "booklets" / (read.run + suffix)
    if problem == "missing":
        path.unlink()
    elif problem == "malformed":
        path.write_text("{broken")
    elif problem == "shape":
        path.write_text("[]")
    else:
        data = json.loads(path.read_text())
        if kind == "report":
            data["sheets"][0]["front_left"] = "p1"
        else:
            data["sheet_count"] += 1
        path.write_text(json.dumps(data))
    assert not verdict(tmp_path, task, output, pin)["valid"]


@pytest.mark.parametrize(
    "bad",
    [
        None,
        {},
        [],
        {"pages": None},
        {"pages": [None]},
        {"pages": [""]},
        {"pages": ["   "]},
        {"pages": ["x", "x"]},
        {"pages": ["__BLANK__"]},
        {"pages": ["x" * 41]},
        {"pages": [str(i) for i in range(33)]},
    ],
)
def test_invalid_task(bad):
    assert not verifier.verify_input("read_layout", bad)["valid"]


@pytest.mark.parametrize(
    "bad",
    [
        None,
        {},
        [],
        {"task": TASK, "prior_runs": None},
        {"task": TASK, "prior_runs": [None]},
        {"task": TASK, "prior_runs": ["a" * 32, "a" * 32]},
    ],
)
def test_malformed_reference_without_crashing(tmp_path, bad):
    task, _, read = start(tmp_path)
    _, output = save(tmp_path, task, read)
    assert not verifier.verify_output("pin_document", task, bad, str(tmp_path))["valid"]
    assert not verdict(tmp_path, task, output, bad)["valid"]


def test_old_runs_and_changed_task(tmp_path):
    task, pin, read = start(tmp_path)
    _, first = save(tmp_path, task, read)
    task2, pin2, read2 = start(tmp_path)
    _, second = save(tmp_path, task2, read2)
    assert read.run != read2.run
    assert verdict(tmp_path, task2, second, pin2)["valid"]
    assert not verdict(tmp_path, task2, first, pin2)["valid"]
    other = build_output({"pages": ["other"]}, BookletInput)
    assert not verdict(tmp_path, other, first, pin)["valid"]


def test_malformed_report_and_traversal(tmp_path):
    task, pin, read = start(tmp_path)
    _, output = save(tmp_path, task, read)
    data = plain_output(output)
    for wrong in [
        None,
        {},
        [],
        {**data, "run": "../outside"},
        {**data, "sheets": [None]},
        {**data, "sheets": [{**data["sheets"][0], "sheet": True}]},
    ]:
        assert not verdict(tmp_path, task, wrong, pin)["valid"]


def test_save_checks_run_and_task(tmp_path):
    from contract import SaveInput
    from plugin.save_booklet import save_booklet

    task, _, read = start(tmp_path)
    _, output = save(tmp_path, task, read)
    data = plain_output(output)
    data["run"] = "../outside"
    with pytest.raises(ValueError, match="token"):
        save_booklet(build_output(data, SaveInput), tmp_path)
    data["run"] = read.run
    data["task"] = {"pages": ["wrong"]}
    with pytest.raises(ValueError, match="another document"):
        save_booklet(build_output(data, SaveInput), tmp_path)


def test_schema_has_typed_fields():
    from slimconfig import output_schema

    from contract import TASKS, TOOLS

    for given, made in list(TOOLS.values()) + list(TASKS.values()):
        assert output_schema(given)["type"] == "object"
        assert output_schema(made)["type"] == "object"


def test_read_layout_no_longer_leaks_the_fold():
    import tempfile

    with tempfile.TemporaryDirectory() as folder:
        _, _, read = start(folder)
    assert set(plain_output(read)) == {"run", "task", "padded_pages", "sheet_count"}
    assert read.sheet_count == 2


EIGHT_PAGES = ["p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8"]
SIX_PAGES = ["a", "b", "c", "d", "e", "f"]
MISTAKES = [
    (mistake, pages)
    for pages in (EIGHT_PAGES, SIX_PAGES)
    for mistake in ("reading_order", "back_swapped", "inside_out", "front_swapped", "off_by_one")
] + [("blank_first", SIX_PAGES), ("no_blanks", SIX_PAGES)]  # these two need padding, so 8 pages cannot test them


@pytest.mark.parametrize("mistake,pages", MISTAKES)
def test_plausible_agent_mistakes_are_rejected(tmp_path, mistake, pages):
    from tests.helpers import FIELDS, fold

    task, pin, read = start(tmp_path, {"pages": pages})
    padded = list(read.padded_pages)
    correct = fold(padded)
    if mistake == "reading_order":  # fill each sheet front-left to back-right in reading order
        sheets = [
            {"sheet": i + 1, **dict(zip(FIELDS, padded[4 * i : 4 * i + 4]))} for i in range(len(padded) // 4)
        ]
    elif mistake == "back_swapped":  # rotate the back side
        sheets = [{**s, "back_left": s["back_right"], "back_right": s["back_left"]} for s in correct]
    elif mistake == "inside_out":  # inner sheet first but renumbered 1..n
        sheets = [{**s, "sheet": i + 1} for i, s in enumerate(reversed(correct))]
    elif mistake == "blank_first":  # pad at the front instead of the end
        fronted = ["__BLANK__"] * (len(padded) - len(pages)) + pages
        sheets = fold(fronted)
    elif mistake == "front_swapped":
        sheets = [{**s, "front_left": s["front_right"], "front_right": s["front_left"]} for s in correct]
    elif mistake == "off_by_one":  # classic mistake: peel from the wrong end by one position
        sheets = [{**s, "front_left": padded[(len(padded) - 2 * i) % len(padded)]} for i, s in enumerate(correct)]
    else:  # drop blanks and compact
        sheets = [s for s in correct if "__BLANK__" not in s.values()]
    assert sheets != correct, "the simulated mistake must differ from the correct plan"
    _, output = save(tmp_path, task, read, sheets)
    assert not verdict(tmp_path, task, output, pin)["valid"]


def test_whitespace_and_case_must_be_copied_exactly(tmp_path):
    pages = ["Cover", "  kept spaces  ", "章 一", "back"]
    task, pin, read = start(tmp_path, {"pages": pages})
    good = assign(read)
    _, output = save(tmp_path, task, read, good)
    assert verdict(tmp_path, task, output, pin)["valid"]
    for field, wrong in [("back_left", "kept spaces"), ("front_left", "BACK"), ("front_right", "cover"), ("back_right", "章一")]:
        bad = deepcopy(good)
        bad[0][field] = wrong
        _, output = save(tmp_path, task, read, bad)
        assert not verdict(tmp_path, task, output, pin)["valid"]
