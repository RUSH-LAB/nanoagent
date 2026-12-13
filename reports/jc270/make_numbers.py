"""Build the team report from benchmark results. Run from the checkout root.

uv run --with matplotlib reports/jc270/make_numbers.py
"""

import json
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
import proxy  # noqa: E402
import run  # noqa: E402


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    labels: list[str] = MISSING
    models: list[str] = MISSING
    model_labels: list[str] = MISSING
    harnesses: list[str] = MISSING
    comparison_models: list[str] = MISSING
    baseline: str = MISSING
    variant: str = MISSING
    repeats: int = MISSING


def tex(text):
    """Escape captured diagnostics for pdfLaTeX, including phonetic symbols."""
    escapes = {"\\": r"\textbackslash{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
               "<": r"\textless{}", ">": r"\textgreater{}"}
    escapes.update({c: "\\" + c for c in "&%$#_{}"})
    return "".join(escapes.get(c, c if c.isascii() else f"U+{ord(c):04X}") for c in text)


def right(r):
    return r["result"]["error"] is None and r["result"]["check"]["correct"]


def missing_block(r):
    return r["result"]["error"] is None and not right(r) and r["result"]["check"]["reason"] in {
        "the final reply has no <answer> ... </answer> block", "no <answer> block in the final reply",
    }


def why(r):
    """Group repeated diagnostics without including identifiers or tool payloads."""
    error = r["result"]["error"]
    if missing_block(r):
        return "Verifier found no answer block"
    if error and "invalid request (400)" in error:
        return "Model request rejected (HTTP 400)"
    if error and "Connection reset by peer" in error:
        return "Proxy connection reset by peer"
    if error and "combined input and output tokens" in error:
        return "Request exceeded the provider context window (HTTP 400)"
    if error and error.startswith("OpenRouter answered"):
        return error.split(": {")[0]
    if error and error.startswith("dsh ended with status"):
        detail = error.split("Received arguments")[0]
        if "Tool call" in detail:
            return "dsh rejected malformed tool arguments"
    message = error if error is not None else r["result"]["check"]["reason"]
    message = re.sub(r"/Users/[^ /]+/|user_[A-Za-z0-9]+", "[redacted]", " ".join(message.split()))
    if mismatch := re.fullmatch(r"(line \d+) is '(.+)', expected '(.+)'", message):
        line, given, expected = mismatch.groups()
        if r["run"]["task"] == "ca-overtime-payroll":
            fields = r"(.+): regular (.+), overtime (.+), double time (.+), gross (.+)"
            a, b = re.fullmatch(fields, given), re.fullmatch(fields, expected)
            if a and b:
                names = ("employee", "regular", "overtime", "double time", "gross")
                for field, first, second in zip(names, a.groups(), b.groups(), strict=True):
                    if first != second:
                        return f"Verifier {line} {field} {first}, expected {second}"
        if r["run"]["task"] == "whs-handicap-index" and len(given) > 48:
            return f"Verifier {line} starts with {given[:18]}..., expected {expected}"
    if len(message) > 116:
        message = message[:65] + " ... " + message[-45:]
    return ("Harness " if error else "Verifier ") + message


def diagnostics(r, folder):
    entries = json.loads((folder / "transcript.json").read_text())["entries"]
    r["tmp"] = any(e["type"] == "tool_result" and "no such file or directory: /tmp/" in str(e["content"]).lower() for e in entries)
    r["polls"] = sum(e["type"] == "assistant_tool_call" and e["content"]["name"] == "write_stdin" for e in entries)


def read_runs(c):
    """Reference cells use the earliest finished record. Repeats start with that same record."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in c.tasks}
    versions = {h: run.harness_version(h) for h in [*c.harnesses, c.variant]}
    found = defaultdict(list)
    attempts = []
    for folder in (ROOT / "outputs").glob("task-*"):
        task = folder.name.split("--")[0][5:]
        if task not in hashes or f"--task-code-hash-{hashes[task]}--benchmark-version-{version}--" not in folder.name:
            continue
        result = folder / "result.json"
        if not result.exists():
            failure = folder / "setup_error.txt"
            if failure.exists():
                attempts.append(failure)
            continue
        r = json.loads(result.read_text())
        k = r["run"]
        h, m = k["harness"], k["model"]
        if h not in versions or k["harness_version"] != versions[h] or m not in c.models:
            continue
        if (k["task"], k["task_code_hash"], k["benchmark_version"]) != (task, hashes[task], version):
            raise ValueError(f"Metadata mismatch in {folder.name}")
        if h in (c.baseline, c.variant) and m in c.comparison_models:
            diagnostics(r, folder)
        found[task, h, m, k["case"]].append(r)
    reference, trials = defaultdict(list), defaultdict(list)
    for t in c.tasks:
        for case in plugins.use_cases(t):
            for m in c.models:
                expected = None
                for h in [*c.harnesses, c.variant]:
                    compare = h in (c.baseline, c.variant) and m in c.comparison_models
                    if h == c.variant and not compare:
                        continue
                    n = c.repeats if compare else 1
                    records = sorted(found[t, h, m, case.id], key=lambda r: r["run"]["started_at"])[:n]
                    if len(records) != n:
                        raise ValueError(f"Need {n} runs of {t} {case.id} {m} {h}, found {len(records)}")
                    for r in records:
                        inputs = r["given"]["user_prompt"], r["given"]["skill"], r["result"]["expected"]
                        if expected is not None and inputs != expected:
                            raise ValueError(f"Unmatched inputs on {t} {case.id} {m} {h}")
                        expected = inputs
                    if h in c.harnesses:
                        reference[t, h, m].append(records[0])
                    if compare:
                        trials[t, h, m].extend(records)
    return reference, trials, attempts


def stats(records):
    eff = [r["efficiency"] for r in records]
    return dict(n=len(records), right=sum(map(right, records)), errors=sum(r["result"]["error"] is not None for r in records),
                missing=sum(map(missing_block, records)), cost=sum(e["cost_usd"] for e in eff),
                seconds=mean(e["seconds"]["total"] for e in eff), calls=mean(e["tool_calls"] for e in eff),
                **{key: mean(e["tokens"][key] for e in eff) for key in ("cached_input", "input", "output")})


def failure_lines(records, label):
    groups = defaultdict(list)
    for r in records:
        if not right(r):
            groups[why(r)].append(r["run"]["case"])
    return [rf"\noindent\textbf{{{label}}} {', '.join(ids)}\quad {tex(reason)}\par" for reason, ids in groups.items()]


def task0(c, refs, names):
    parts = []
    for task in c.tasks:
        rows, failures = [], []
        for m in c.models:
            for h in c.harnesses:
                records = refs[task, h, m]
                s = stats(records)
                rows.append(f"{names[m]} & {h} & {s['cached_input']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f} & {s['right']}/{s['n']} & {s['seconds']:.1f} " + r"\\")
                failures.extend(failure_lines(records, f"{names[m]} / {h}"))
            rows.append(r"\midrule")
        parts += [r"\clearpage", rf"\taskheading{{{task}}}", r"\begin{center}\small\renewcommand{\arraystretch}{0.95}\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrrrcr@{}}\toprule",
                  r"Model & Harness & Cached & Input & Output & Right & Seconds\\\midrule", *rows[:-1],
                  r"\bottomrule\end{tabular*}\end{center}", r"\textbf{Failures by case}\par\begingroup\fontsize{8.5}{9.5}\selectfont\raggedright\setlength{\parskip}{0pt}",
                  *failures, r"\endgroup"]
    return parts


def attempt_log(files):
    """List non-scored attempts separately, including charges recorded in their raw logs."""
    lines = []
    for f in sorted(files):
        task, _, _, case, harness, _, model, start = f.parent.name.split("--")
        msg = f.read_text().splitlines()[-1]
        if "no clock for" in msg:
            msg = "Proxy lacked timing for a model call"
        elif "which it never reported" in msg:
            msg = "Tool result lacked a matching reported call"
        elif "user text parts" in msg:
            msg = "Prompt appeared twice in a request"
        elif msg.startswith("FileNotFoundError"):
            msg = "Missing " + Path(msg.rstrip("'")).name
        else:
            msg = tex(msg[:78])
        raw = f.parent / "raw/model"
        charge = f"USD {proxy.spent(raw)[1]:.5f}" if (raw / "calls.jsonl").exists() else "cost unavailable"
        lines.append(rf"\noindent\textbf{{{task[5:]} {case[5:]}}} / {harness[8:]} / {model.split('_',1)[1]} / {start[-12:-6]}\quad {msg} ({charge}).\par")
    return lines


def row(label, s, records):
    return (f"{label} & {s['right']}/{s['n']} & {s['errors']} & {s['missing']} & {s['calls']:.2f} & {s['output']:,.0f} & "
            f"{s['seconds']:.1f} & {sum(r['tmp'] for r in records)} & {sum(r['polls'] for r in records)} " + r"\\")


def comparison(c, trials, names):
    """One line per task and arm. Cases are consecutive, so stride by the repeat count for each trial."""
    tables, stability = [], []
    totals, cases = [], []
    for m in c.comparison_models:
        tables += [rf"\subsection*{{{names[m]} results}}",
                   r"\begin{center}\footnotesize\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lrrrrrrrr@{}}\toprule",
                   r"Task / arm & Right & Err & No block & Calls & Output & Sec & Path & Poll\\\midrule"]
        for t, label in zip(c.tasks, c.labels, strict=True):
            a, b = (trials[t, h, m] for h in (c.baseline, c.variant))
            tables += [row(label + " / base", stats(a), a), row(label + " / variant", stats(b), b), r"\addlinespace[2pt]"]
            for i in range(0, len(a), c.repeats):
                marks = ["".join("E" if r["result"]["error"] else "R" if right(r) else "W" for r in arm[i:i+c.repeats]) for arm in (a, b)]
                cases.append(f"| {names[m]} | {t} | {a[i]['run']['case']} | {marks[0]} | {marks[1]} |")
        tables.append(r"\midrule")
        for h, arm in ((c.baseline, "base"), (c.variant, "variant")):
            records = [r for t in c.tasks for r in trials[t, h, m]]
            s = stats(records)
            tables.append(row("All / " + arm, s, records))
            eff = [r["efficiency"] for r in records]
            tokens = [sum(e["tokens"][key] for e in eff) for key in ("cached_input", "input", "output")]
            totals.append(f"| {names[m]} | {h} | {s['right']}/{s['n']} | {tokens[0]:,} | {tokens[1]:,} | {tokens[2]:,} | "
                          f"{sum(e['seconds']['total'] for e in eff):,.1f} | {s['cost']:.4f} |")
            for index in range(c.repeats):
                r = stats(records[index::c.repeats])
                stability.append(f"{names[m]} & {arm} & {index + 1} & {r['right']}/{r['n']} & {r['output']:,.0f} & {r['seconds']:.1f} & {r['calls']:.2f} " + r"\\")
        tables += [r"\bottomrule\end{tabular*}\end{center}"]
    md = ["# Matched Codex trials", "", "Each row uses the same model and cases for both arms. Tokens and elapsed seconds are totals across runs. Input includes cached tokens.", "",
          "| Model | Harness | Right | Cached | Input | Output | Seconds | USD |", "|---|---|---:|---:|---:|---:|---:|---:|", *totals, "",
          "R means correct, W means verifier rejection, and E means execution error. Each sequence follows the start time within the case and arm.", "",
          "| Model | Task | Case | Codex | Variant |", "|---|---|---|---|---|", *cases]
    write("comparison.md", md)
    write("comparison.tex", tables)
    write("trials.tex", stability)


def numbers(c, refs, trials, attempts, names):
    lines = []

    def define(name, value):
        lines.append(rf"\newcommand{{\{name}}}{{{value}}}")

    all_refs = [r for group in refs.values() for r in group]
    # A reference reused in the comparison is the same record in both lists.
    distinct = {id(r): r for records in [*refs.values(), *trials.values()] for r in records}
    define("TotalRuns", len(distinct))
    define("TotalCost", f"{sum(r['efficiency']['cost_usd'] for r in distinct.values()):.2f}")
    define("TaskCount", len(c.tasks))
    define("Attempts", len(attempts))
    define("ReferenceRuns", len(all_refs))
    define("TrialCount", c.repeats)
    define("BenchmarkVersion", plugins.benchmark_version())
    define("VariantVersion", run.harness_version(c.variant))
    define("BaseVersion", run.harness_version(c.baseline))
    for m in c.models:
        s = stats([r for (t, h, model), records in refs.items() if model == m for r in records])
        name = names[m].replace("-", "")
        for k in ("n", "right", "errors", "missing"):
            define(name + "Ref" + k.title(), s[k])
        if m not in c.comparison_models:
            continue
        for h, arm in ((c.baseline, "Base"), (c.variant, "Variant")):
            records = [r for t in c.tasks for r in trials[t, h, m]]
            s = stats(records)
            for key in ("n", "right", "missing", "errors"):
                define(name + arm + key.title(), s[key])
            for key, precision in (("input", 0), ("output", 0), ("seconds", 1), ("calls", 2), ("cost", 2)):
                define(name + arm + key.title(), f"{s[key]:,.{precision}f}")
            define(name + arm + "Path", sum(r["tmp"] for r in records))
            define(name + arm + "Poll", sum(r["polls"] for r in records))
        a, b = (stats([r for t in c.tasks for r in trials[t, h, m]]) for h in (c.baseline, c.variant))
        for key in ("output", "seconds", "cost"):
            define(name + "Change" + key.title(), f"{100 * abs(b[key] / a[key] - 1):.1f}")
    pilot = [r for t in c.tasks for r in refs[t, c.baseline, c.models[0]]]
    define("PilotRight", sum(map(right, pilot)))
    define("PilotCases", len(pilot))
    define("PilotPath", sum(r["tmp"] for r in pilot))
    define("PilotPoll", sum(r["polls"] for r in pilot))
    define("PilotCalls", f"{stats(pilot)['calls']:.2f}")
    rows = []
    for task in c.tasks:
        calls = stats(refs[task, c.baseline, c.models[0]])["calls"]
        level = "Hard" if calls > 4 else "Medium" if calls > 2 else "Easy"
        rows.append(f"{task} & {plugins.task_code_hash(task)} & {calls:.1f} & {level} " + r"\\")
    write("pilot.tex", rows)
    write("numbers.tex", lines)


def figure(c, trials, names):
    """Paired means by model and task, with a shared accuracy scale."""
    fig, axes = plt.subplots(len(c.comparison_models), 3, figsize=(8.4, 6.8), layout="constrained", squeeze=False)
    for i, m in enumerate(c.comparison_models):
        groups = [[stats(trials[t, h, m]) for t in c.tasks] for h in (c.baseline, c.variant)]
        for j, (metric, title) in enumerate([("output", "Output tokens"), ("seconds", "Seconds"), ("right", "Correct (%)")]):
            ax = axes[i, j]
            ys = list(range(len(c.tasks)))
            a, b = [[100 * s["right"] / s["n"] if metric == "right" else s[metric] for s in arm] for arm in groups]
            ax.hlines(ys, a, b, color="#aac0cd", lw=2, zorder=1)
            ax.scatter(a, ys, color="#164563", s=33, label="Codex", zorder=2)
            ax.scatter(b, ys, color="#cf5226", marker="D", s=15, label="Variant", zorder=3)
            ax.set_yticks(ys, c.labels if not j else [], fontsize=8)
            ax.set_ylim(len(ys) - 0.5, -0.5)
            if metric == "right":
                ax.set_xlim(-6, 106)
            else:
                ax.set_xlim(left=0)
            if metric == "output":
                ax.xaxis.set_major_formatter(lambda value, _: f"{value / 1000:g}k" if value else "0")
            ax.tick_params(length=0, labelsize=8)
            ax.spines[:].set_visible(False)
            ax.grid(axis="x", color="#e0e8ec", linewidth=0.6)
            ax.set_axisbelow(True)
            ax.set_title(f"{names[m]} / {title}", fontsize=9, loc="left", fontweight="bold")
    fig.savefig(HERE / "main_plot.pdf")
    plt.close(fig)


def write(name, lines):
    (HERE / name).write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(c):
    names = dict(zip(c.models, c.model_labels, strict=True))
    refs, trials, attempts = read_runs(c)
    numbers(c, refs, trials, attempts, names)
    write("task0.tex", task0(c, refs, names))
    write("attempts.tex", attempt_log(attempts))
    comparison(c, trials, names)
    figure(c, trials, names)


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
