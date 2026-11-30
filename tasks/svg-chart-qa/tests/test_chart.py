from __future__ import annotations

import re
from pathlib import Path

import pytest

from contract import ChartInput, QuestionKind
from plugin.chart import CHART_FILE, draw_chart, make_chart, render_svg

SEEDS = range(200)


def test_the_same_seed_draws_the_same_chart(tmp_path: Path) -> None:
    given = ChartInput(seed=42, question=QuestionKind.LARGEST)
    first = draw_chart(given, tmp_path)
    assert draw_chart(given, tmp_path) == first
    assert (tmp_path / CHART_FILE).read_text() == first.svg
    assert render_svg(make_chart(ChartInput(seed=43, question=QuestionKind.LARGEST))) != first.svg


@pytest.mark.parametrize("kind", list(QuestionKind))
def test_every_kind_has_an_unambiguous_answer(kind: QuestionKind) -> None:
    for seed in SEEDS:
        chart = make_chart(ChartInput(seed=seed, question=kind))
        gap = -(-chart.axis_max // 20)  # ceil(5% of the axis)
        assert 4 <= len(chart.values) <= 8 and all(gap <= value <= chart.axis_max for value in chart.values)
        value = dict(zip(chart.categories, chart.values))
        match kind:
            case QuestionKind.VALUE_OF:
                assert chart.number == value[chart.targets[0]]
            case QuestionKind.LARGEST | QuestionKind.SMALLEST:
                first, second = sorted(chart.values, reverse=kind is QuestionKind.LARGEST)[:2]
                assert abs(first - second) >= gap and value[chart.category] == first
            case QuestionKind.DIFFERENCE:
                assert chart.number == value[chart.targets[0]] - value[chart.targets[1]] >= gap
            case QuestionKind.COUNT_ABOVE:
                assert all(abs(each - chart.threshold) >= gap for each in chart.values)
                assert chart.number == sum(each > chart.threshold for each in chart.values)


def test_the_svg_shows_only_ticks_and_category_labels() -> None:
    for seed in SEEDS:
        chart = make_chart(ChartInput(seed=seed, question=QuestionKind.VALUE_OF))
        texts = re.findall(r"<text[^>]*>([^<]*)</text>", render_svg(chart))
        ticks = [str(chart.axis_max * step // 5) for step in range(6)]
        assert texts == ticks + chart.categories


def test_bar_heights_encode_the_values() -> None:
    chart = make_chart(ChartInput(seed=7, question=QuestionKind.VALUE_OF))
    heights = [float(height) for height in re.findall(r'<rect class="bar"[^>]* height="([^"]+)"', render_svg(chart))]
    scale = chart.plot_height / chart.axis_max
    assert [round(height / scale) for height in heights] == chart.values


def test_refuses_a_seed_out_of_range(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="seed"):
        draw_chart(ChartInput(seed=1_000_000, question=QuestionKind.LARGEST), tmp_path)
    with pytest.raises(ValueError, match="seed"):
        draw_chart(ChartInput(seed=-1, question=QuestionKind.LARGEST), tmp_path)
