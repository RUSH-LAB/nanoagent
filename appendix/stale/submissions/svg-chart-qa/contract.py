"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    DRAW_CHART = "draw_chart"
    ANSWER_KEY = "answer_key"


class Task(Enum):
    ANSWER_CHART_QUESTION = "answer-chart-question"


class QuestionKind(Enum):
    VALUE_OF = "value_of"
    LARGEST = "largest"
    SMALLEST = "smallest"
    DIFFERENCE = "difference"
    COUNT_ABOVE = "count_above"


@dataclass
class ChartInput(Output):
    seed: Annotated[int, "Which chart to draw: a whole number from 0 to 999999; the same seed always draws the same chart"]
    question: Annotated[
        QuestionKind,
        "value_of: one bar's value; largest / smallest: the category with the largest / smallest value;"
        " difference: how much larger one bar is than another; count_above: how many bars exceed a threshold",
    ]


@dataclass
class DrawOutput(Output):
    path: Annotated[str, "The chart's SVG file, relative to the workspace"]
    svg: Annotated[str, "The chart as SVG text: a vertical bar chart with axis ticks and category labels, no value labels"]
    question: Annotated[str, "The question to answer about the chart"]


@dataclass
class AnswerKeyOutput(Output):
    kind: Annotated[QuestionKind, "The kind of question asked"]
    question: Annotated[str, "The question, as draw_chart states it"]
    categories: Annotated[list[str], "The chart's categories, left to right"]
    values: Annotated[list[int], "Each category's value, in the same order"]
    axis_max: Annotated[int, "The y-axis's top tick value"]
    targets: Annotated[list[str], "The categories the question names: one for value_of, two for difference, else none"]
    threshold: Annotated[int | None, "The count_above threshold, else null"]
    category: Annotated[str | None, "The answer for largest and smallest questions, else null"]
    number: Annotated[float | None, "The answer for value_of, difference and count_above questions, else null"]


@dataclass
class AnswerOutput(Output):
    category: Annotated[
        str | None, "For largest and smallest questions: the category label as written on the chart; else null"
    ]
    number: Annotated[
        float | None, "For value_of, difference and count_above questions: the answer (a count is a whole number); else null"
    ]


TOOLS = {
    Tool.DRAW_CHART: (ChartInput, DrawOutput),
    Tool.ANSWER_KEY: (ChartInput, AnswerKeyOutput),
}
TASKS = {Task.ANSWER_CHART_QUESTION: (ChartInput, AnswerOutput)}
