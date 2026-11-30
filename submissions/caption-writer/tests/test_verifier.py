from __future__ import annotations

import json
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import CaptionOutput, CheckInput, CheckOutput, PicturesInput, ViewOutput
from plugin.captions import check_caption, find_caption, view_pictures

TASK = "caption-the-difference"
INPUTS = Path(__file__).parent / "evals" / "inputs"


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def _pictures(name: str) -> PicturesInput:
    return build_output(json.loads((INPUTS / f"{name}.json").read_text()), PicturesInput)


def _check(caption: str, *, name: str = "01-moved-sideways", reference=..., tmp_path: Path) -> dict:
    pictures = _pictures(name)
    reference = plain_output(find_caption(pictures, tmp_path)) if reference is ... else reference
    built = None if reference is None else build_output(reference, CaptionOutput)
    output = build_output({"caption": caption}, CaptionOutput)
    return verifier.verify_task(TASK, pictures, output, built, str(tmp_path))


def test_approves_the_tools_and_the_reference_caption(tmp_path: Path) -> None:
    for path in sorted(INPUTS.glob("*.json")):
        pictures = _pictures(path.stem)
        reference = plain_output(find_caption(pictures, tmp_path))
        viewed = build_output(plain_output(view_pictures(pictures, tmp_path)), ViewOutput)
        assert verifier.verify_input("view_pictures", pictures)["valid"] is True
        assert verifier.verify_output("view_pictures", pictures, viewed, str(tmp_path))["valid"] is True
        for caption in [reference["caption"], "white anywhere", "red near the top"]:
            asked = CheckInput(first=pictures.first, second=pictures.second, caption=caption)
            checked = build_output(plain_output(check_caption(asked, tmp_path)), CheckOutput)
            assert verifier.verify_output("check_caption", asked, checked, str(tmp_path))["valid"] is True
        built = build_output(reference, CaptionOutput)
        assert verifier.verify_output("find_caption", pictures, built, str(tmp_path))["valid"] is True
        verdict = _check(reference["caption"], name=path.stem, tmp_path=tmp_path)
        assert verdict["valid"] is True and verdict["score"] == 1.0, (path.stem, verdict)


def test_accepts_other_captions_that_tell_the_pictures_apart(tmp_path: Path) -> None:
    for caption in [
        "red in top-left",
        "no red in top-right",
        "red in column 1",
        "red in left half and green in row 6",  # one fact fails on the second; that is enough
        "Red in the TOP LEFT",
        "R in top-left",
    ]:
        assert _check(caption, tmp_path=tmp_path)["valid"] is True, caption


def test_refuses_a_caption_not_true_of_the_first_and_names_its_facts(tmp_path: Path) -> None:
    verdict = _check("red in top-right and green in row 6", tmp_path=tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0
    assert "not true of the first picture" in verdict["message"]
    assert verdict["details"]["fails_on_first"] == ["red in top-right"]
    assert verdict["details"]["one_answer"] == "red in top-left"


def test_refuses_a_caption_true_of_both(tmp_path: Path) -> None:
    for caption in ["green in row 6", "red anywhere", "no blue anywhere"]:
        verdict = _check(caption, tmp_path=tmp_path)
        assert verdict["valid"] is False and "also true of the second" in verdict["message"], caption


def test_refuses_a_caption_that_cannot_be_read(tmp_path: Path) -> None:
    for caption, message in [
        ("", "the caption is empty"),
        ("red near the top", "fact 1 ('red near the top') is not a fact"),
        ("red in top-left and pink in row 1", "'pink' is not a color"),
        ("red in top-left, red in row 1, red in column 1, red in left half", "more than 3"),
    ]:
        verdict = _check(caption, tmp_path=tmp_path)
        assert verdict["valid"] is False and message in verdict["message"], (caption, verdict["message"])


def test_refuses_a_pinned_caption_that_does_not_tell_them_apart(tmp_path: Path) -> None:
    pictures = _pictures("01-moved-sideways")
    for broken in [{"caption": "green in row 6"}, {"caption": "red in top-right"}, {"caption": "nonsense"}]:
        built = build_output(broken, CaptionOutput)
        assert verifier.verify_output("find_caption", pictures, built, str(tmp_path))["valid"] is False
        assert _check("red in top-left", reference=broken, tmp_path=tmp_path)["valid"] is False
    assert _check("red in top-left", reference=None, tmp_path=tmp_path)["valid"] is False


def test_refuses_a_view_that_differs_from_the_input_or_the_saved_file(tmp_path: Path) -> None:
    pictures = _pictures("01-moved-sideways")
    viewed = plain_output(view_pictures(pictures, tmp_path))
    changed = {**viewed, "second": viewed["first"]}
    for broken in [changed, {**viewed, "question": "Which picture is brighter?"}]:
        verdict = verifier.verify_output("view_pictures", pictures, build_output(broken, ViewOutput), str(tmp_path))
        assert verdict["valid"] is False and "not the one saved" in verdict["message"]
    (tmp_path / viewed["path"]).write_text(json.dumps({key: value for key, value in changed.items() if key != "path"}))
    verdict = verifier.verify_output("view_pictures", pictures, build_output(changed, ViewOutput), str(tmp_path))
    assert verdict["valid"] is False and "not the input's" in verdict["message"]
    (tmp_path / viewed["path"]).unlink()
    verdict = verifier.verify_output("view_pictures", pictures, build_output(viewed, ViewOutput), str(tmp_path))
    assert verdict["valid"] is False


def test_refuses_a_check_that_is_not_what_the_facts_say(tmp_path: Path) -> None:
    pictures = _pictures("01-moved-sideways")
    asked = CheckInput(first=pictures.first, second=pictures.second, caption="green in row 6")
    honest = plain_output(check_caption(asked, tmp_path))
    for change in [
        {"tells_apart": True},
        {"true_of_second": False},
        {"fails_on_second": ["green in row 6"]},
        {"problem": "green in row 6 is not a fact"},
    ]:
        verdict = verifier.verify_output("check_caption", asked, build_output({**honest, **change}, CheckOutput), ".")
        assert verdict["valid"] is False, change


def test_refuses_pictures_no_caption_tells_apart() -> None:
    checker = ["KWKWKW", "WKWKWK"] * 3
    pictures = build_output({"first": checker, "second": checker[:5] + ["KWKWKW"]}, PicturesInput)
    for tool in ["view_pictures", "find_caption", "check_caption"]:
        verdict = verifier.verify_input(tool, pictures)
        assert verdict["valid"] is False and "no caption can tell" in verdict["message"]
