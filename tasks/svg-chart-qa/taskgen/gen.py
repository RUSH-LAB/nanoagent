"""Writes svg-chart-qa charts with the student's make_chart and render_svg (src/plugin/chart.py). Run from the
submission root with uv: uv run python <this> <out folder> <case> <seed> <kind>; prints the question and values."""

import sys
from pathlib import Path

sys.path[:0] = [".", "src"]
from contract import ChartInput, QuestionKind  # noqa: E402
from plugin.chart import make_chart, render_svg  # noqa: E402

out, case, seed, kind = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3]), QuestionKind(sys.argv[4])
chart = make_chart(ChartInput(seed=seed, question=kind))
(out / case).mkdir(parents=True, exist_ok=True)
(out / case / "chart.svg").write_text(render_svg(chart), encoding="utf-8")
print(case, seed, kind.value, chart.axis_max, chart.plot_height, chart.question, list(zip(chart.categories, chart.values)),
      chart.category or chart.number)
