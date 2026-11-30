"""view_pictures: the view it returns is the one it saved, and it is the input's pictures, colors and regions."""

import json
from pathlib import Path

from .checks import COLORS, REGIONS, result, verify_pictures

QUESTION = "Which caption is true of the first picture and false of the second?"


def verify_input(value):
    return verify_pictures(value)


def verify_output(input_value, output_value, workspace):
    returned = {
        "first": output_value.first,
        "second": output_value.second,
        "colors": output_value.colors,
        "regions": output_value.regions,
        "question": output_value.question,
    }
    path = Path(workspace) / output_value.path
    if not path.is_file() or json.loads(path.read_text(encoding="utf-8")) != returned:
        return result(False, "the returned view is not the one saved in the workspace", path=output_value.path)
    if output_value.question != QUESTION:
        return result(False, "the question is not the task's", question=output_value.question)
    if (output_value.first, output_value.second) != (input_value.first, input_value.second):
        return result(False, "the view's pictures are not the input's")
    used = [letter for letter in COLORS if letter in "".join(input_value.first + input_value.second)]
    if output_value.colors != [f"{letter} {COLORS[letter]}" for letter in used]:
        return result(False, "the view's colors are not the ones the pictures use", colors=output_value.colors)
    if sorted(output_value.regions) != sorted(REGIONS):
        return result(False, "the view's regions are not the ones a fact may name", regions=output_value.regions)
    return result(True, "the pictures are viewed", path=output_value.path, colors=len(used))
