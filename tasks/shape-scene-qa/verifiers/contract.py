"""The student's contract.py, cut to the types the copied solver uses; slimconfig's Output is a plain base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Output:
    """slimconfig's Output base, which only adds JSON Schema and building: a plain base here."""


class Color(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"
    YELLOW = "yellow"
    PURPLE = "purple"
    GRAY = "gray"


class Shape(Enum):
    SQUARE = "square"
    CIRCLE = "circle"
    TRIANGLE = "triangle"


class Size(Enum):
    SMALL = "small"
    LARGE = "large"


OBJECT_ID = "An object's id: 1, 2, ... in reading order (top to bottom by y, then left to right by x)"


@dataclass
class SceneObject(Output):
    id: Annotated[int, OBJECT_ID]
    shape: Shape
    color: Color
    size: Annotated[Size, "small (25 px across) or large (51 px across)"]
    x: Annotated[int, "The center's x in pixels from the left edge"]
    y: Annotated[int, "The center's y in pixels from the top edge: a larger y is lower in the image"]
    width: Annotated[int, "Width in pixels"]
    height: Annotated[int, "Height in pixels"]
