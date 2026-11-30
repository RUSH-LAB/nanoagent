from __future__ import annotations

import math
import random
from dataclasses import dataclass
from pathlib import Path

from contract import AnswerKeyOutput, ChartInput, DrawOutput, QuestionKind

SEEDS = 1_000_000  # a seed is in range(SEEDS)
CATEGORIES = (
    "Apples", "Bananas", "Cherries", "Dates", "Figs", "Grapes", "Kiwis", "Lemons",
    "Limes", "Mangoes", "Melons", "Oranges", "Papayas", "Peaches", "Pears", "Plums",
)  # fmt: skip
BARS = (4, 8)  # fewest and most bars
AXIS_MAXES = (50, 80, 100, 200, 250)  # each divisible by TICKS, so every tick label is a whole number
PLOT_HEIGHTS = (240, 270, 300, 330, 360)  # pixels, so a unit is rarely a whole number of pixels
TICKS = 5  # intervals on the y-axis
# The least gap, as a share of the axis, between an answer and what it could be mistaken for: the
# runner-up bar, the threshold, or the smaller bar of a difference.
MARGIN = 0.05
ATTEMPTS = 1000
CHART_FILE = "chart.svg"
LEFT, TOP, RIGHT, BOTTOM = 60, 20, 20, 40  # plot margins, in pixels
SLOT, BAR = 60, 36  # each category's width and its bar's width, in pixels


@dataclass(frozen=True)
class Chart:
    kind: QuestionKind
    question: str
    categories: list[str]
    values: list[int]
    axis_max: int
    plot_height: int
    targets: list[str]
    threshold: int | None
    category: str | None
    number: float | None


def make_chart(given: ChartInput) -> Chart:
    """The chart and question ``given`` names: the same seed and kind always make the same chart."""
    if not 0 <= given.seed < SEEDS:
        raise ValueError(f"seed must be from 0 to {SEEDS - 1}, not {given.seed}")
    rng = random.Random(f"{given.seed}:{given.question.value}")
    axis_max = rng.choice(AXIS_MAXES)
    plot_height = rng.choice(PLOT_HEIGHTS)
    gap = math.ceil(MARGIN * axis_max)
    for _ in range(ATTEMPTS):
        count = rng.randint(*BARS)
        categories = rng.sample(CATEGORIES, count)
        # Every bar is at least `gap` tall, so none is too short to see.
        values = [rng.randint(gap, axis_max) for _ in range(count)]
        asked = _ask(rng, given.question, categories, values, axis_max, gap)
        if asked is not None:
            question, targets, threshold, category, number = asked
            return Chart(
                given.question, question, categories, values, axis_max, plot_height, targets, threshold, category, number
            )
    raise RuntimeError(f"no unambiguous {given.question.value} chart for seed {given.seed} in {ATTEMPTS} attempts")


def _ask(rng, kind, categories, values, axis_max, gap):
    """The question, its targets, threshold and answer, or None when these values make it ambiguous."""
    match kind:
        case QuestionKind.VALUE_OF:
            index = rng.randrange(len(values))
            return f'What is the value of "{categories[index]}"?', [categories[index]], None, None, float(values[index])
        case QuestionKind.LARGEST | QuestionKind.SMALLEST:
            largest = kind is QuestionKind.LARGEST
            first, second = sorted(values, reverse=largest)[:2]
            if abs(first - second) < gap:
                return None
            word = "largest" if largest else "smallest"
            return f"Which category has the {word} value?", [], None, categories[values.index(first)], None
        case QuestionKind.DIFFERENCE:
            larger, smaller = sorted(rng.sample(range(len(values)), 2), key=lambda index: values[index], reverse=True)
            if values[larger] - values[smaller] < gap:
                return None
            names = [categories[larger], categories[smaller]]
            question = f'How much larger is the value of "{names[0]}" than the value of "{names[1]}"?'
            return question, names, None, None, float(values[larger] - values[smaller])
        case QuestionKind.COUNT_ABOVE:
            threshold = rng.randint(round(0.2 * axis_max), round(0.8 * axis_max))
            if any(abs(value - threshold) < gap for value in values):
                return None
            above = sum(value > threshold for value in values)
            return f"How many categories have a value greater than {threshold}?", [], threshold, None, float(above)


def _number(value: float) -> str:
    """A coordinate to two decimals, without trailing zeros."""
    return f"{value:.2f}".rstrip("0").rstrip(".")


def render_svg(chart: Chart) -> str:
    """The chart as a vertical bar chart: axes, labelled y ticks and category labels, and no value labels."""
    width = LEFT + SLOT * len(chart.values) + RIGHT
    height = TOP + chart.plot_height + BOTTOM
    base = TOP + chart.plot_height  # the x-axis's y, where value 0 is
    scale = chart.plot_height / chart.axis_max  # pixels per unit
    header = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="sans-serif" font-size="12">'
    )
    lines = [header]
    for step in range(TICKS + 1):
        value = chart.axis_max * step // TICKS
        y = base - value * scale
        lines.append(f'<line x1="{LEFT}" y1="{_number(y)}" x2="{width - RIGHT}" y2="{_number(y)}" stroke="#dddddd"/>')
        lines.append(f'<text x="{LEFT - 8}" y="{_number(y + 4)}" text-anchor="end">{value}</text>')
    lines.append(f'<line x1="{LEFT}" y1="{TOP}" x2="{LEFT}" y2="{base}" stroke="#333333"/>')
    lines.append(f'<line x1="{LEFT}" y1="{base}" x2="{width - RIGHT}" y2="{base}" stroke="#333333"/>')
    for index, (category, value) in enumerate(zip(chart.categories, chart.values, strict=True)):
        x = LEFT + index * SLOT + (SLOT - BAR) / 2
        bar = value * scale
        lines.append(
            f'<rect class="bar" x="{_number(x)}" y="{_number(base - bar)}" width="{BAR}" height="{_number(bar)}" fill="#4e79a7"/>'
        )
        lines.append(f'<text x="{_number(x + BAR / 2)}" y="{base + 18}" text-anchor="middle">{category}</text>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def draw_chart(given: ChartInput, workspace: Path) -> DrawOutput:
    chart = make_chart(given)
    svg = render_svg(chart)
    (workspace / CHART_FILE).write_text(svg, encoding="utf-8")
    return DrawOutput(path=CHART_FILE, svg=svg, question=chart.question)


def answer_key(given: ChartInput, workspace: Path) -> AnswerKeyOutput:
    """The pinned answer to the question ``given`` names; NanoAgent runs it before the agent, out of its sight."""
    chart = make_chart(given)
    return AnswerKeyOutput(
        kind=chart.kind,
        question=chart.question,
        categories=chart.categories,
        values=chart.values,
        axis_max=chart.axis_max,
        targets=chart.targets,
        threshold=chart.threshold,
        category=chart.category,
        number=chart.number,
    )
