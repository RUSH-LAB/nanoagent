"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

class Output:
    """slimconfig's base of a typed output, which the solver does not need."""


class Tool(Enum):
    VIEW_PICTURES = "view_pictures"
    CHECK_CAPTION = "check_caption"
    FIND_CAPTION = "find_caption"


class Task(Enum):
    CAPTION_THE_DIFFERENCE = "caption-the-difference"


@dataclass
class PicturesInput(Output):
    first: Annotated[
        list[str], "The first picture, 6 rows of 6 pixels, top to bottom, one color letter per pixel (K W R G B Y O P)"
    ]
    second: Annotated[list[str], "The second picture, drawn the same way"]


@dataclass
class CheckInput(Output):
    first: Annotated[list[str], "The first picture, exactly as view_pictures returned it"]
    second: Annotated[list[str], "The second picture, exactly as view_pictures returned it"]
    caption: Annotated[str, "The caption to check: 1 to 3 facts such as 'red in top-left and no blue in row 6'"]


@dataclass
class ViewOutput(Output):
    path: Annotated[str, "The view's JSON file, relative to the workspace"]
    first: Annotated[list[str], "The first picture, row by row; row 1 is the top"]
    second: Annotated[list[str], "The second picture, row by row; row 1 is the top"]
    colors: Annotated[list[str], "Each color letter in the pictures and its word, such as 'R red'"]
    regions: Annotated[list[str], "Every region a fact may name"]
    question: Annotated[str, "The question to answer about the pictures"]


@dataclass
class CheckOutput(Output):
    true_of_first: Annotated[bool, "Whether every fact of the caption holds in the first picture"]
    true_of_second: Annotated[bool, "Whether every fact of the caption holds in the second picture"]
    tells_apart: Annotated[bool, "Whether the caption is true of the first picture and false of the second"]
    fails_on_first: Annotated[list[str], "The facts that do not hold in the first picture"]
    fails_on_second: Annotated[list[str], "The facts that do not hold in the second picture"]
    problem: Annotated[str, "Why the caption cannot be read, or empty"]


@dataclass
class CaptionOutput(Output):
    caption: Annotated[
        str,
        "A caption true of the first picture and false of the second: 1 to 3 facts joined by 'and' or commas, "
        "each '<color> in <region>' or 'no <color> in <region>'",
    ]


TOOLS = {
    Tool.VIEW_PICTURES: (PicturesInput, ViewOutput),
    Tool.CHECK_CAPTION: (CheckInput, CheckOutput),
    Tool.FIND_CAPTION: (PicturesInput, CaptionOutput),
}
TASKS = {Task.CAPTION_THE_DIFFERENCE: (PicturesInput, CaptionOutput)}
