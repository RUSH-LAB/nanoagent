from __future__ import annotations

import json
from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier.checks
from contract import CheckInput, PicturesInput
from plugin.captions import (
    REGIONS,
    VIEW_FILE,
    check_caption,
    facts,
    find_caption,
    holds,
    pictures_problem,
    view_pictures,
)

INPUTS = Path(__file__).parent / "evals" / "inputs"
# Every eval input's reference caption, worked out by hand: its file name says which case it is.
EXPECTED = {
    "01-moved-sideways": "red in top-left",
    "02-moved-down": "blue in top-left",
    "03-recolored": "yellow in top-right",
    "04-removed": "yellow in top-left",
    "05-added": "no purple in top-right",
    "06-one-pixel": "red in bottom-right",
    "07-one-row": "no black in top-left",
    "08-middle": "no red in row 2",
    "09-mirror": "orange in bottom-left",
    "10-rearranged": "red in top-left",
    "11-colors-swapped": "no white in top-left",
    "12-busy": "no orange in bottom-left",
    "13-two-colors": "black in top-right",
    "14-several-changes": "no black in top-left",
    "15-shifted-line": "green in bottom-left",
}
WHITE = ["WWWWWW"] * 6
CHECKER = ["KWKWKW", "WKWKWK"] * 3


def _pictures(name: str) -> PicturesInput:
    return build_output(json.loads((INPUTS / f"{name}.json").read_text()), PicturesInput)


def _with(name: str, **changes) -> PicturesInput:
    return build_output({**plain_output(_pictures(name)), **changes}, PicturesInput)


def test_each_region_holds_its_pixels() -> None:
    for region, (rows, columns) in REGIONS.items():
        pixels = {(row, column) for row in rows for column in columns}
        assert pixels == set(verifier.checks.REGIONS[region]), region
        for row in range(6):
            for column in range(6):
                picture = ["".join("R" if (r, c) == (row, column) else "W" for c in range(6)) for r in range(6)]
                assert holds(picture, False, "R", region) is ((row, column) in pixels), (region, row, column)
    assert len(REGIONS["middle"][0]) * len(REGIONS["middle"][1]) == 4


def test_a_caption_is_read_forgivingly() -> None:
    expected = [(False, "R", "top-left"), (True, "B", "row 6")]
    for caption in [
        "red in top-left and no blue in row 6",
        "Red in the top left, NO blue in   row 6",
        "R in top-left, no B in the row 6 and",
    ]:
        assert facts(caption) == expected, caption
        assert verifier.checks.read_caption(caption)[0] == [(False, "red", "top-left"), (True, "blue", "row 6")]
    for caption in ["no green anywhere", "no green in anywhere", "No G anywhere"]:
        assert facts(caption) == [(True, "G", "anywhere")], caption
        assert verifier.checks.read_caption(caption)[0] == [(True, "green", "anywhere")], caption


@pytest.mark.parametrize(
    "caption",
    [
        "",
        " , and ",
        "red near the top",
        "pink in top-left",
        "red in top-middle",
        "red in row 7",
        "red top-left",
        "red in top-left, blue in row 1, green in row 2, white in row 3",
    ],
)
def test_a_caption_that_cannot_be_read_is_refused(caption: str) -> None:
    with pytest.raises(ValueError):
        facts(caption)
    assert verifier.checks.read_caption(caption)[0] is None


def test_every_eval_input_has_its_intended_reference(tmp_path: Path) -> None:
    assert sorted(path.stem for path in INPUTS.glob("*.json")) == sorted(EXPECTED)
    for name, expected in EXPECTED.items():
        pictures = _pictures(name)
        assert pictures_problem(pictures) is None is verifier.checks.pictures_problem(pictures), name
        assert find_caption(pictures, tmp_path).caption == expected, name


def test_the_view_is_the_pictures_their_colors_and_the_regions(tmp_path: Path) -> None:
    viewed = view_pictures(_pictures("01-moved-sideways"), tmp_path)
    assert viewed.colors == ["W white", "R red", "G green"]
    assert len(viewed.regions) == 22 and viewed.regions[0] == "top-left"
    saved = json.loads((tmp_path / VIEW_FILE).read_text())
    assert saved == {key: value for key, value in plain_output(viewed).items() if key != "path"}


def test_checking_a_caption_says_which_facts_fail_where(tmp_path: Path) -> None:
    pictures = plain_output(_pictures("01-moved-sideways"))

    def check(caption: str):
        return check_caption(build_output({**pictures, "caption": caption}, CheckInput), tmp_path)

    right = check("red in top-left and green in row 6")
    assert (right.true_of_first, right.true_of_second, right.tells_apart) == (True, False, True)
    assert (right.fails_on_first, right.fails_on_second) == ([], ["red in top-left"])
    both = check("green in row 6")
    assert (both.true_of_first, both.true_of_second, both.tells_apart) == (True, True, False)
    backwards = check("red in top-right")
    assert backwards.fails_on_first == ["red in top-right"] and backwards.tells_apart is False
    unread = check("red near the top")
    assert "fact 1 ('red near the top') is not a fact" in unread.problem and unread.tells_apart is False


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        ({"first": ["WWWWW"] * 6}, "6 rows of 6"),
        ({"second": WHITE[:5]}, "6 rows of 6"),
        ({"first": WHITE[:5] + ["WWWWWX"]}, "color letters"),
        ({"first": ["wwwwww"] * 6}, "color letters"),
        ({"second": json.loads((INPUTS / "01-moved-sideways.json").read_text())["first"]}, "the same"),
        # Every row, column and quarter of either checker holds both black and white.
        ({"first": CHECKER, "second": CHECKER[:5] + ["KWKWKW"]}, "no caption can tell"),
    ],
)
def test_refuses_pictures_no_caption_tells_apart(changes: dict, problem: str, tmp_path: Path) -> None:
    pictures = _with("01-moved-sideways", **changes)
    assert problem in pictures_problem(pictures)
    assert problem in verifier.checks.pictures_problem(pictures)
    with pytest.raises(ValueError, match=problem):
        find_caption(pictures, tmp_path)
