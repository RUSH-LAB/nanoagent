"""Build report tables, macros and figure from version-matched outputs.

Run uv run --with matplotlib reports/cf57/make_analysis.py from the project root.
"""
import csv
import json
import re
import runpy
import sys
from collections import defaultdict
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from statistics import mean, median

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import load_config

from make_numbers import ReportConfig

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
from run import harness_version  # noqa: E402

sys.path.insert(0, str(ROOT / "tasks/semantic-open-grading/verifiers"))
import panel  # noqa: E402


LATEX_ESCAPES = {
    **{char: "\\" + char for char in "&%$#_{}"},
    "\\": r"\textbackslash{}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "<": r"\textless{}",
    ">": r"\textgreater{}",
    "→": r"\ensuremath{\to}",
}


def tex(text: str) -> str:
    text = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", text)
    text = " ".join(text.split())
    return " ".join(
        r"\allowbreak{}".join(
            "".join(LATEX_ESCAPES.get(char, char) for char in word[start:start + 18])
            for start in range(0, len(word), 18)
        )
        for word in text.split(" ")
    )


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def why(result: dict) -> str:
    outcome = result["result"]
    if outcome["error"] is None:
        return re.sub(r"'[^'\n]+/workspace/([^'\n]+)'", r"'workspace/\1'", outcome["check"]["reason"])
    error = outcome["error"]
    message = re.search(r'"message"\s*:\s*("(?:[^"\\]|\\.)*")', error)
    prefix, _, body = error.partition(": {")
    if body.startswith(('"error"', '"type":"error"')) and message:
        return f"{prefix}. {json.loads(message[1])}"
    return error


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, mean tokens and seconds per run, and total cost."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    seconds = [r["efficiency"]["seconds"]["total"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "input": mean(t["input"] for t in tokens),
        "cached": mean(t["cached_input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "seconds": mean(seconds),
        "median_seconds": median(seconds),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }




def status(result):
    if result["result"]["error"] is not None:
        return "error"
    return "pass" if right(result) else "incorrect"


class Task(StrEnum):
    DIGITIZE = "exam-digitization"
    CHOICES = "noisy-mcq-grading"
    OPEN = "semantic-open-grading"
    MATH = "regents-algebra-grading"
    ELA = "regents-ela-grading"


@dataclass
class AnalysisConfig(ReportConfig):
    repeats: int = MISSING
    variants: dict[Task, list[str]] = MISSING
    stability: dict[Task, list[str]] = MISSING


LABELS = dict(zip(Task, ["Digitization", "Noisy MCQ", "Open responses", "Algebra II", "ELA"], strict=True))


def collect(report, *, references_only=False):
    if set(report.tasks) != set(report.variants):
        raise ValueError("Task coverage differs from report.yaml")
    version = plugins.benchmark_version()
    hashes = {t: plugins.task_code_hash(t) for t in report.tasks}
    harnesses = set(report.harnesses)
    if not references_only:
        harnesses.update(*report.variants.values())
    versions = {h: harness_version(h) for h in harnesses}
    found = defaultdict(list)
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text())
        r = result["run"]
        if (r["benchmark_version"] == version and hashes.get(r["task"]) == r["task_code_hash"]
                and versions.get(r["harness"]) == r["harness_version"] and r["model"] in report.models):
            result["folder"] = path.parent
            found[r["task"], r["model"], r["harness"], r["case"]].append(result)
    groups = {}
    for task in report.tasks:
        cases = [case.id for case in plugins.use_cases(task)]
        for model in report.models:
            primary = not references_only and model == report.models[0]
            variants = report.variants[task] if primary else []
            for harness in report.harnesses + variants:
                repeats = report.repeats if primary and harness in report.stability.get(task, []) else 1
                packets = []
                for case in cases:
                    key = task, model, harness, case
                    eligible = sorted(found[key], key=lambda r: r["run"]["started_at"])
                    if len(eligible) < repeats:
                        raise ValueError(f"{key}: need {repeats}, found {len(eligible)}")
                    packets.append(eligible[:repeats])
                groups[task, model, harness] = list(zip(*packets, strict=True))
    return groups


def ledger(groups):
    with (HERE / "attempts.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        fields = ["task", "case", "task_code_hash", "benchmark_version", "model", "harness", "harness_version", "started_at"]
        writer.writerow([*fields, "trial", "status", "input", "cached_input", "uncached_input", "output",
                         "tool_calls", "variant_calls", "seconds", "cost_usd", "failure_reason",
                         "model_calls", "reasoning_tokens", "model_s", "tools_s", "overhead_s", "first_token_s",
                         "pdf_searches"])
        for trials in groups.values():
            for i, trial in enumerate(trials, 1):
                for r in trial:
                    usage = r["efficiency"]
                    tokens = usage["tokens"]
                    calls = []
                    searches = 0
                    if r["run"]["harness"].startswith("pi-"):
                        entries = json.loads((r["folder"] / "transcript.json").read_text())["entries"]
                        for entry in entries:
                            if entry["type"] == "assistant_tool_call" and entry["content"]["name"].startswith("mcp__"):
                                call = entry["content"]
                                calls.append(call["name"])
                                if call["name"] == "mcp__source__pages" and call["arguments"].get("search"):
                                    searches += 1
                    r["pdf_searches"] = searches
                    r["used_tool"] = bool(calls)
                    writer.writerow([*(r["run"][key] for key in fields), i, status(r), tokens["input"],
                                     tokens["cached_input"], tokens["input"] - tokens["cached_input"],
                                     tokens["output"], usage["tool_calls"], " ".join(calls),
                                     usage["seconds"]["total"], usage["cost_usd"], "" if right(r) else why(r),
                                     usage["model_calls"], tokens["reasoning"],
                                     *(usage["seconds"][k] for k in ("model", "tools", "overhead", "first_token")),
                                     searches])


def line(*cells):
    return " & ".join(map(str, cells)) + r" \\"


def time_pair(results, key):
    values = [r["efficiency"]["seconds"][key] for r in results]
    return f"{mean(values):.2f} / {median(values):.2f}"


def regents(task, harness, results):
    expected = runpy.run_path(str(ROOT / "tasks" / task / "verifiers/ratings.py"))["expected"]
    matched = total = 0
    for r in results:
        entries = json.loads((r["folder"] / "transcript.json").read_text())["entries"]
        replies = [e["content"] for e in entries if e["type"] == "assistant_message"]
        blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
        rows = [" ".join(row.split()) for row in blocks[-1].splitlines() if row.strip()] if blocks else []
        for wanted in expected(r["run"]["case"]):
            if wanted.startswith("Total:") or " counts " in wanted:
                continue
            total += 1
            prefix = wanted.split()[0] + " "
            matched += [row for row in rows if row.startswith(prefix)] == [wanted]
    return line(LABELS[task], harness, f"{matched}/{total}",
                *(time_pair(results, key) for key in ("model", "tools", "overhead")))


def resources(result):
    e = result["efficiency"]
    tokens = e["tokens"]
    return (tokens["input"], tokens["cached_input"], tokens["output"], e["tool_calls"],
            e["seconds"]["total"], e["cost_usd"] * 100)


def metrics(label, results):
    s = stats(results)
    columns = list(zip(*map(resources, results), strict=True))
    leading = [label, f"{s['right']}/{s['runs']}", f"{100*s['right']/s['runs']:.1f}",
               sum(status(r) == "error" for r in results)]
    lines = []
    for fn in (mean, median):
        values = [f"{fn(col):{fmt}}" for col, fmt in zip(columns, [",.0f"]*3 + [".1f", ".1f", ".3f"], strict=True)]
        if fn is mean:
            lines.append(line(*leading, *values, f"{s['cost']:.3f}"))
        else:
            lines.append(r"\hspace{1em}" + line(r"\emph{Median}", "", "", "", *values, ""))
    return "\n".join(lines)


def case_means(trials):
    values = {}
    for trial in trials:
        for result in trial:
            r = result["run"]
            key = (r["model"], r["task"], r["case"], r["task_code_hash"])
            values.setdefault(key, []).append(resources(result))
    if any(len(rows) != len(trials) for rows in values.values()):
        raise ValueError("Incomplete repeated cases")
    return {key: tuple(map(mean, zip(*rows, strict=True))) for key, rows in values.items()}


def reductions(baseline, variant):
    base, changed = case_means(baseline), case_means(variant)
    if base.keys() != changed.keys() or len(baseline) != len(variant):
        raise ValueError("Unmatched cases or trial counts")
    columns = []
    for i in range(len(resources(baseline[0][0]))):
        changes = [100 * (1 - changed[k][i] / row[i]) for k, row in base.items() if row[i]]
        if changes and len(changes) != len(base):
            raise ValueError("Partial zero denominators require reporting the eligible count")
        columns.append(f"{median(changes):.1f}" if changes else "---")
    return columns


def agreement(label, results):
    errors = []
    accepted = 0
    for result in results:
        path = result["folder"] / "workspace/grades.csv"
        if status(result) == "error" or not path.exists():
            if right(result):
                raise ValueError(path)
            continue
        try:
            marks = list(panel.evaluate(path, result["run"]["case"]))
        except (ValueError, csv.Error):
            if right(result):
                raise
            continue
        accepted += sum(v in good for _, _, v, _, good in marks)
        errors.extend(v - center for _, _, v, center, _ in marks)
    return line(label, len(errors), errors.count(0), accepted,
                f"{mean(map(abs, errors)):.3f}" if errors else "--", f"{mean(errors):+.3f}" if errors else "--")


def plot(groups, report):
    fig, axes = plt.subplots(1, 3, figsize=(9, 2.6), sharey=True)
    for ax, key, title in zip(axes, ("input", "seconds", "cost"), ("Input tokens", "Wall time", "Cost"), strict=True):
        for i, task in enumerate(report.tasks):
            base, variant = (stats(groups[task, report.models[0], h][0])[key] for h in ("pi", "pi-combined"))
            ratio = variant / base
            ax.barh(i, ratio, height=0.57, color="#15746d" if ratio <= 1 else "#ae512a")
            ax.text(ratio + 0.03, i, f"{ratio:.2f}", va="center", fontsize=9)
        ax.axvline(1, color="#243848", lw=1, ls="--")
        ax.set_xlim(0, max(1.28, ax.get_xlim()[1] * 1.2))
        ax.set_xticks([0, 0.5, 1])
        ax.set_title(title, loc="left", fontsize=11, weight="bold")
        ax.set_yticks(range(len(report.tasks)), [LABELS[t] for t in report.tasks])
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelsize=9)
    axes[0].invert_yaxis()
    fig.tight_layout()
    fig.savefig(HERE / "comparison.pdf")


def main(report):
    groups = collect(report)
    ledger(groups)
    primary, second = report.models
    model_names = {primary: "DeepSeek", second: "Qwen"}
    tables = defaultdict(list)

    def define(name, value):
        tables["analysis_numbers"].append(r"\newcommand{\%s}{%s}" % (name, value))

    pi, combined = ([r for t in report.tasks for r in groups[t, primary, h][0]] for h in ("pi", "pi-combined"))
    for label, runs in [("Pi", pi), ("Combined", combined)]:
        tables["overview"].append(metrics(label, runs))
        define(label + "Pass", f"{sum(map(right, runs))}/{len(runs)}")
    paired = reductions([pi], [combined])
    tables["changes"].append(line("All tasks", "pi-combined", *paired))
    keys = [("Input", "input", 0), ("Time", "seconds", 4), ("Cost", "cost", 5)]
    for label, key, _ in keys:
        define(label + "Reduction", f"{100*(1-stats(combined)[key]/stats(pi)[key]):.1f}")
    for label, _, i in keys:
        define(label + "Paired", paired[i])
    define("Gained", sum(right(b) and not right(a) for a, b in zip(pi, combined, strict=True)))
    define("Lost", sum(right(a) and not right(b) for a, b in zip(pi, combined, strict=True)))
    refs = [r for (_, _, h), trials in groups.items() if h in report.harnesses for r in trials[0]]
    define("ReferenceCount", len(refs))
    for label, outcome in [("Passed", "pass"), ("Failed", "incorrect"), ("Errors", "error")]:
        define("Reference" + label, sum(status(r) == outcome for r in refs))
    define("ReferenceCost", f"{stats(refs)['cost']:.2f}")
    define("TrialCount", len(groups[Task.CHOICES, primary, "pi"]))
    extra = [r for (_, _, h), trials in groups.items() for trial in trials[int(h in report.harnesses):] for r in trial]
    define("ExtraCount", len(extra))
    define("ExtraCost", f"{stats(extra)['cost']:.2f}")
    baselines = {
        "pi-lsh": "pi-order", "pi-cache": "pi-direct", "pi-bloom": "pi-direct",
        "pi-context-bloom": "pi-context", "pi-context-index": "pi-context",
    }
    for t in report.tasks:
        task = LABELS[t]
        heading = r"\multicolumn{11}{l}{\textbf{" + task + r"}}\\"
        for m, name in [(primary, "references"), (second, "qwen")]:
            tables[name].append(heading)
            for h in report.harnesses:
                tables[name].append(metrics(h, groups[t, m, h][0]))
        tables["results"].append(heading)
        if t in report.stability:
            tables["pooled"].append(heading)
        baseline = groups[t, primary, "pi"]
        tables["baseline"].append(metrics(task, baseline[0]))
        for h in ["pi", *report.variants[t]]:
            trials = groups[t, primary, h]
            results = trials[0]
            tables["results"].append(metrics(h, results))
            if h.startswith("pi-context"):
                searches = [r["pdf_searches"] for r in results]
                used = sum(n > 0 for n in searches)
                tables["retrieval"].append(line(task, h, used, sum(searches), sum(searches)-used,
                                                f"{median(resources(r)[0] for r in results):,.0f}",
                                                time_pair(results, "tools")))
                if t == Task.ELA and h == "pi-context-index":
                    largest = max(results, key=lambda r: resources(r)[0])
                    define("LargestCase", largest["run"]["case"])
                    define("LargestInput", f"{resources(largest)[0]:,}")
                    define("LargestSearches", largest["pdf_searches"])
            if t.startswith("regents-"):
                tables["papers"].append(regents(t, h, results))
            if h != "pi":
                tables["changes"].append(line(task, h, *reductions(baseline[:1], trials[:1])))
                if len(trials) > 1 and len(baseline) == len(trials):
                    saved = reductions(baseline, trials)
                    tables["controls"].append(line(task, "pi", h, *saved))
                    if h == "pi-direct":
                        define("DirectInput", saved[0])
                        define("DirectTime", saved[4])
                if h in baselines:
                    control = baselines[h]
                    tables["controls"].append(line(task, control, h,
                                                   *reductions(groups[t, primary, control][:len(trials)], trials)))
                pairs = list(zip(baseline[0], results, strict=True))
                fresh = [resources(r)[0] - resources(r)[1] for r in results]
                tables["paired"].append(line(task, h, sum(r["used_tool"] for r in results),
                                             f"{mean(fresh):,.0f} / {median(fresh):,.0f}",
                                             *(sum(resources(a)[i] > resources(b)[i] for a, b in pairs)
                                               for i in (0, 4, 5))))
            if len(trials) > 1:
                runs = [r for trial in trials for r in trial]
                tables["pooled"].append(metrics(h, runs))
                totals = [stats(trial) for trial in trials]
                tables["stability"].append(line(task, h, "/".join(str(s["right"]) for s in totals),
                                                *(f"{min(s[k] for s in totals):,.0f}--{max(s[k] for s in totals):,.0f}"
                                                  for k in ("input", "seconds")), f"{stats(runs)['median_seconds']:.1f}"))
    for (t, m, h), trials in groups.items():
        label = f"{model_names[m]} / {h}"
        if t == Task.OPEN:
            for i, trial in enumerate(trials, 1):
                tables["agreement"].append(agreement(f"{label} ({i})" if len(trials) > 1 else label, trial))
            if len(trials) > 1:
                tables["agreement"].append(agreement(label + " (all)", [r for trial in trials for r in trial]))
        bad = [(i, r) for i, trial in enumerate(trials, 1) for r in trial if not right(r)]
        if bad:
            tables["failures"].append(r"\paragraph{" + LABELS[t] + " / " + label + "}")
            for i, r in bad:
                reason = why(r).encode("ascii", "backslashreplace").decode()
                tables["failures"].append(r"\noindent " + r["run"]["case"] + f"/{i} " + status(r) + ". " + tex(reason) + r"\par")
    sweep = ["./run.sh sweep"]
    for name in ("tasks", "harnesses", "models"):
        sweep.append(f"'{name}=[{','.join(getattr(report, name))}]'")
    tables["reference_tables"] = [
        r"\topic{Reference sweep}",
        r"\begin{scriptsize}\begin{verbatim}",
        (" " + chr(92) + "\n  ").join(sweep),
        r"\end{verbatim}\end{scriptsize}",
    ]
    for key, model in [("references", primary), ("qwen", second)]:
        tables["reference_tables"].extend([
            r"\clearpage\subsection*{Task 0 reference results for " + model_names[model] + "}",
            r"{\small\texttt{" + tex(model) + r"}. First current attempt per case. Each pair shows means and medians. "
            r"Input includes cached tokens. Calls count tool uses. Seconds and cents are per attempt. "
            r"USD is total cost. Errors count as failures. See Appendix B for reasons.}",
            r"{\scriptsize\metrics{" + key + "}}",
        ])
    for name, rows in tables.items():
        (HERE / f"{name}.tex").write_text("\n".join(rows) + "\n")
    plot(groups, report)


def load_report():
    return load_config(AnalysisConfig, [str(HERE / "report.yaml"), str(HERE / "analysis.yaml"), *sys.argv[1:]])


if __name__ == "__main__":
    main(load_report())
