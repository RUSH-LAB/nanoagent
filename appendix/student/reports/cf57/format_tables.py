"""Render the original cf57 measurements with the joint report's table layout."""
import csv
import re
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
TABLES = HERE / "tables"
TABLES.mkdir(exist_ok=True)


def group(rows, label, columns):
    if rows:
        rows.append(r"\midrule")
    rows.append(rf"\taskrow{{{columns}}}{{{label}}}")


def save(name, rows):
    (TABLES / f"{name}.tex").write_text("\n".join(rows) + "\n")


def row(values):
    return " & ".join(values) + r" \\"


def exam_baselines():
    with (HERE / "attempts.csv").open() as stream:
        trials = [r for r in csv.DictReader(stream) if r["harness"] == "pi" and r["trial"] == "1"]
    rows = []
    tasks = {
        "exam-digitization": "Digitization",
        "noisy-mcq-grading": "Noisy MCQ",
        "semantic-open-grading": "Open responses",
        "regents-algebra-grading": "Algebra II",
        "regents-ela-grading": "ELA",
    }
    for model, title in (("deepseek/deepseek-v4.1-flash-1017", "DeepSeek V4.1 Flash"),
                         ("qwen/qwen3.5-flash-02-23", "Qwen 3.5 Flash")):
        group(rows, title, 11)
        for task, label in [*tasks.items(), (None, r"\textbf{All five tasks}")]:
            runs = [r for r in trials if r["model"] == model and (task is None or r["task"] == task)]
            if len(runs) != (10 if task else 50):
                raise ValueError((model, task, len(runs)))
            times = [float(r["seconds"]) for r in runs]
            costs = [float(r["cost_usd"]) for r in runs]
            rows.append(row([
                label, f'{sum(r["status"] == "pass" for r in runs)}/{len(runs)}',
                *(f"{mean(int(r[k]) for r in runs):,.0f}" for k in ("input", "cached_input", "output")),
                *(f"{mean(int(r[k]) for r in runs):.1f}" for k in ("model_calls", "tool_calls")),
                f"{mean(times):.1f}", f"{median(times):.1f}", f"{mean(costs):.4f}", f"{sum(costs):.2f}",
            ]))
    save("exam-baselines", rows)


def measurements(name):
    means, details = [], []
    lines = iter((HERE / f"{name}.tex").read_text().splitlines())
    for line in lines:
        if line.startswith(r"\multicolumn"):
            label = re.search(r"\\textbf\{([^}]+)\}", line)[1]
            group(means, label, 8)
            group(details, label, 10)
            continue
        avg = line.removesuffix(r" \\").split(" & ")
        med = next(lines).removesuffix(r" \\").split(" & ")
        if len(avg) != 11 or len(med) != 11 or "Median" not in med[0]:
            raise ValueError(line)
        means.append(row([*avg[:7], avg[8]]))
        details.append(row([avg[0], *med[4:7], med[8], avg[7], med[7], avg[9], med[9], avg[10]]))
    save(name, means)
    save(name + "-details", details)


def grouped(name):
    rows = []
    title = {"All tasks": "All five tasks", "DeepSeek": "DeepSeek V4.1 Flash", "Qwen": "Qwen 3.5 Flash"}
    previous = None
    for line in (HERE / f"{name}.tex").read_text().splitlines():
        if name == "agreement":
            line = line.replace(" / ", " & ", 1)
        label, *values = line.removesuffix(r" \\").split(" & ")
        if label != previous:
            group(rows, title.get(label, label), len(values))
            previous = label
        rows.append(row(values))
    save(name, rows)


overview = (HERE / "overview.tex").read_text().splitlines()
save("overview", [line.replace("Pi &", "pi &").replace("Combined &", "pi-combined &") for line in overview])
exam_baselines()
for name in ("references", "qwen", "results", "pooled"):
    measurements(name)
for name in ("changes", "paired", "retrieval", "stability", "controls", "papers", "agreement"):
    grouped(name)
