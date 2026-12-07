"""Checks that no svg-chart-qa case is degenerate: each plausible misreading of the chart changes at least one case's
answer. Run from tasks/svg-chart-qa/verifiers. With "pool <folder> <question args per case...>" it scans candidates."""

import importlib
import inspect
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, ".")
import chart  # noqa: E402

right_read = chart.read_chart


def reader(plot_top):
    def read(case, name):
        root = ET.parse(chart.CASES / case / name).getroot()
        svg = chart.SVG
        bars = sorted(root.iter(f"{svg}rect"), key=lambda rect: float(rect.get("x")))
        texts = list(root.iter(f"{svg}text"))
        ticks = [int(text.text) for text in texts if text.get("text-anchor") == "end"]
        grid = sorted(float(line.get("y1")) for line in root.iter(f"{svg}line") if line.get("stroke") == "#dddddd")
        tick_text = sorted(float(t.get("y")) for t in texts if t.get("text-anchor") == "end")
        base = float(bars[0].get("y")) + float(bars[0].get("height"))
        top = plot_top(grid, tick_text, root)
        scale = max(ticks) / (base - top)
        labels = sorted((float(t.get("x")), t.text) for t in texts if t.get("text-anchor") == "middle")
        return [(label, round(float(bar.get("height")) * scale))
                for (_, label), bar in zip(labels, bars, strict=True)]
    return read


MISTAKES = {
    "top tick's text taken for its gridline": dict(read_chart=reader(plot_top=lambda grid, text, root: text[0])),
    "plot height taken from the whole picture": dict(read_chart=reader(plot_top=lambda grid, text, root: 0)),
}


def swapped(case, name, kind, targets=(), threshold=None):
    if kind == "difference":
        targets = targets[::-1]
    if kind.startswith(("largest", "smallest")):
        kind = kind.replace("smallest", "@").replace("largest", "smallest").replace("@", "largest")
    return right_answer(case, name, kind, targets, threshold)


right_answer = chart.answer
MISTAKES["difference or extreme read the wrong way round"] = dict(answer=swapped)


def changes(patches, cases):
    saved = {key: getattr(chart, key) for key in patches}
    for key, value in patches.items():
        setattr(chart, key, value)
    out = [case for case, (args, want) in cases.items() if chart.expected(*args) != want]
    for key, value in saved.items():
        setattr(chart, key, value)
    return out


if sys.argv[1:2] == ["pool"]:
    from pathlib import Path
    chart.CASES = Path(sys.argv[2])
    cases = {}
    for spec in sys.argv[3:]:
        case, kind, *rest = spec.split(":")
        targets = tuple(rest[0].split(",")) if kind in ("value_of", "difference") else ()
        threshold = int(rest[0]) if kind == "count_above" else None
        args = (case, "chart.svg", kind, targets, threshold)
        cases[case] = (args, chart.expected(*args))
    for name, patches in MISTAKES.items():
        print(name, changes(patches, cases))
    raise SystemExit

CASES = {}
for case in ["001", "002", "003", "004", "005"]:
    module = importlib.import_module(f"verifier_{case}")
    args = eval(f"({re.search(r'expected[(](.*)[)]', inspect.getsource(module)).group(1)},)")  # noqa: S307
    CASES[case] = (args, module.EXPECTED)
results = []
for name, patches in MISTAKES.items():
    changed = changes(patches, CASES)
    print(f"{name}: changes {changed or 'NOTHING'}")
    results.append(bool(changed))
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
