"""Typed contracts for an offline pixel-layer task."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    PIN_CANVAS = "pin_canvas"
    READ_LAYERS = "read_layers"
    SAVE_CANVAS = "save_canvas"


class Task(Enum):
    COMPOSE_CANVAS = "compose-canvas"


class Case(Enum):
    TUTORIAL = "tutorial"
    CLIPPING = "clipping"
    STACKED = "stacked"
    EMPTY = "empty"


class Order(Enum):
    FORWARD = "forward"
    REVERSE = "reverse"


class Color(Enum):
    BLANK = "."
    RED = "R"
    GREEN = "G"
    BLUE = "B"
    YELLOW = "Y"


@dataclass
class ComposeInput(Output):
    case_id: Annotated[Case, "Fixture: tutorial, clipping, stacked or empty"]
    order: Annotated[Order, "forward: listed layer order; reverse: reverse that order"]
    background: Annotated[Color, "Background color: ., R, G, B or Y"]


@dataclass
class LayerOutput(Output):
    id: Annotated[str, "Unique rectangle layer ID"]
    x: Annotated[int, "Left column; may be outside the canvas"]
    y: Annotated[int, "Top row; may be outside the canvas"]
    width: Annotated[int, "Positive rectangle width"]
    height: Annotated[int, "Positive rectangle height"]
    color: Annotated[Color, "Solid opaque fill; . is opaque blank, not transparency"]


@dataclass
class SceneOutput(Output):
    width: Annotated[int, "Canvas columns, from 1 to 8"]
    height: Annotated[int, "Canvas rows, from 1 to 8"]
    layers: Annotated[list[LayerOutput], "Original layers in fixture order"]


@dataclass
class PinOutput(Output):
    task: Annotated[ComposeInput, "Exact task input"]
    scene: Annotated[SceneOutput, "Original source scene pinned out of the agent's sight"]
    prior_runs: Annotated[list[str], "Run IDs already present when reference is pinned"]


@dataclass
class ClippedLayerOutput(Output):
    id: Annotated[str, "Original layer ID"]
    x0: Annotated[int, "Inclusive left boundary after clipping"]
    y0: Annotated[int, "Inclusive top boundary after clipping"]
    x1: Annotated[int, "Exclusive right boundary after clipping"]
    y1: Annotated[int, "Exclusive bottom boundary after clipping"]
    color: Annotated[Color, "Opaque color to paint"]


@dataclass
class ReadOutput(Output):
    run: Annotated[str, "Run token; copy unchanged"]
    task: Annotated[ComposeInput, "Exact task input"]
    width: Annotated[int, "Canvas column count"]
    height: Annotated[int, "Canvas row count"]
    layers: Annotated[
        list[ClippedLayerOutput], "Clipped rectangles in paint order: later entries overwrite earlier ones"
    ]


@dataclass
class SaveInput(Output):
    run: Annotated[str, "Token from read_layers"]
    task: Annotated[ComposeInput, "Exact task input"]
    grid: Annotated[list[list[Color]], "Final colors, top row first and left to right in each row"]


@dataclass
class CanvasOutput(Output):
    run: Annotated[str, "Token from read_layers"]
    task: Annotated[ComposeInput, "Exact task input"]
    grid: Annotated[list[list[Color]], "Saved final color grid"]


TOOLS = {
    Tool.PIN_CANVAS: (ComposeInput, PinOutput),
    Tool.READ_LAYERS: (ComposeInput, ReadOutput),
    Tool.SAVE_CANVAS: (SaveInput, CanvasOutput),
}
TASKS = {Task.COMPOSE_CANVAS: (ComposeInput, CanvasOutput)}
