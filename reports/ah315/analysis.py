"""The report's own numbers beyond Task 0, from the runs in outputs/, the incremental protocol's manifest
(incremental.json) and the harnesses' memories.

    uv run --with matplotlib reports/ah315/analysis.py

It reads report.yaml beside it for the tasks, models and reference harnesses (Task 0's failures are counted on every
model, the comparisons use the first), and writes beside it
results.tex (a macro for every number sections 3-9 state), results_tasks.tex (codex-recall against codex per task),
results_baseline.tex (both harnesses' own numbers per task),
curve.pdf (the change by case as the memory grows), change.pdf (the change per task) and lsh.pdf (LSH's S-curves and
MinHash's estimates). A run counts when it is of its task's current code and the benchmark's current version, and of its
harness's current version; a codex-recall run counts only with the version incremental.json names for its case, whose
memory held the verified runs of the cases before it and nothing else.
"""

import json
import re
import sys
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
from slimconfig import load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harnesses" / "codex-recall"))

import build_library  # noqa: E402
import plugins  # noqa: E402
import run as benchmark_run  # noqa: E402
from make_numbers import DIGITS, ReportConfig, short  # noqa: E402

CODEX, RECALL = "codex", "codex-recall"
PI_ARMS = ["pi", "pi-recall", "pi-recall-always"]
SEEN, HELD = [f"{n:03d}" for n in range(1, 6)], [f"{n:03d}" for n in range(6, 11)]
METRICS = {"Calls": lambda r: r["efficiency"]["tool_calls"], "Output": lambda r: r["efficiency"]["tokens"]["output"],
           "Seconds": lambda r: r["efficiency"]["seconds"]["total"], "Cost": lambda r: r["efficiency"]["cost_usd"],
           "Uncached": lambda r: r["efficiency"]["tokens"]["input"] - r["efficiency"]["tokens"]["cached_input"]}


def name(*parts):
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def right(result):
    return result["result"]["error"] is None and bool(result["result"]["check"]) and result["result"]["check"]["correct"]


def runs(config, manifest):
    """{(task, case, harness): [result, ...]} of the counted runs on the first model, oldest first."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    versions = {harness: benchmark_run.harness_version(harness) for harness in [CODEX, *PI_ARMS]}
    found = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        r = result["run"]
        if r["benchmark_version"] != version or hashes.get(r["task"]) != r["task_code_hash"] or r["model"] != config.models[0]:
            continue
        wanted = manifest["versions"].get(r["case"]) if r["harness"] == RECALL else versions.get(r["harness"])
        if wanted == r["harness_version"]:
            found.setdefault((r["task"], r["case"], r["harness"]), []).append(result)
    for made in found.values():
        made.sort(key=lambda result: result["run"]["started_at"])
    return found


def pooled(found, tasks, cases, harness):
    return [result for task in tasks for case in cases for result in found.get((task, case, harness), [])]


def signed(value):
    """A percent change as typeset: a true minus sign, and a plus sign for a rise."""
    return f"$-${-value:.0f}" if round(value) < 0 else f"$+${value:.0f}"


def change(new, old):
    return 100 * (new - old) / old if old else 0.0


def compare(found, tasks, cases, new, old):
    """{metric: percent change of new against old}, over the pooled runs."""
    a, b = pooled(found, tasks, cases, new), pooled(found, tasks, cases, old)
    return {metric: change(mean(map(get, a)), mean(map(get, b))) for metric, get in METRICS.items()} if a and b else {}


def by_repeat(found, tasks, cases, new, old, metric):
    """The change within each repeat: the k-th run of every case of new against the k-th of old."""
    count = min(len(found.get((t, c, h), [])) for t in tasks for c in cases for h in (new, old))
    get = METRICS[metric]
    return [change(mean(get(found[t, c, new][k]) for t in tasks for c in cases), mean(get(found[t, c, old][k]) for t in tasks for c in cases))
            for k in range(count)]


def task0_failures(config, macros):
    """Task 0: each model and reference harness's runs by outcome (right, wrong answer, no <answer> block, provider
    error), and the provider errors by kind, over the counted runs of every model in report.yaml."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    versions = {harness: benchmark_run.harness_version(harness) for harness in config.harnesses}
    counts = {}
    for path in (ROOT / "outputs").glob("*/result.json"):
        result = json.loads(path.read_text(encoding="utf-8"))
        r, res = result["run"], result["result"]
        if r["benchmark_version"] != version or hashes.get(r["task"]) != r["task_code_hash"] or versions.get(r["harness"]) != r["harness_version"] or r["model"] not in config.models:
            continue
        if res["error"]:
            kind = "Small" if "larger than 10" in res["error"] else "Limit" if " 429" in res["error"] else "Error"
        elif res["check"] and res["check"]["correct"]:
            kind = "Right"
        else:
            kind = "NoAnswer" if "no <answer>" in res["check"]["reason"] else "Wrong"
        key = (name(short(r["model"])), name(r["harness"]))
        counts.setdefault(key, {}).setdefault(kind, 0)
        counts[key][kind] += 1
    for (model, harness), kinds in counts.items():
        for kind in ("Right", "Wrong", "NoAnswer", "Small", "Limit", "Error"):
            macros[f"Task{model}{harness}{kind}"] = kinds.get(kind, 0)
    for model in {m for m, _ in counts}:
        for kind in ("NoAnswer", "Small", "Limit", "Wrong"):
            macros[f"Task{model}All{kind}"] = sum(k.get(kind, 0) for (m, _), k in counts.items() if m == model)


def main(config):
    macros = {"Repeats": 3}
    task0_failures(config, macros)
    config.models = config.models[:1]
    manifest = json.loads((HERE / "incremental.json").read_text(encoding="utf-8"))
    found = runs(config, manifest)

    # The main comparison: codex-recall against codex on the new requests, cases 006-010.
    for label, harness in (("Codex", CODEX), ("Recall", RECALL)):
        made = pooled(found, config.tasks, HELD, harness)
        macros[f"Main{label}Runs"], macros[f"Main{label}Right"] = len(made), sum(map(right, made))
        for metric, get in METRICS.items():
            value = mean(map(get, made))
            macros[f"Main{label}{metric}"] = f"{value:.4f}" if metric == "Cost" else f"{value:,.1f}" if metric in ("Calls", "Seconds") else f"{value:,.0f}"
    for metric, value in compare(found, config.tasks, HELD, RECALL, CODEX).items():
        macros[f"Main{metric}Change"] = signed(value)
        macros[f"Main{metric}Drop"] = f"{-value:.0f}"
        per = by_repeat(found, config.tasks, HELD, RECALL, CODEX, metric)
        macros[f"Main{metric}ChangeMin"], macros[f"Main{metric}ChangeMax"] = signed(min(per)), signed(max(per))
    rows, per_task, baseline_rows, stable = [], {}, {}, {"Output": 0, "Seconds": 0, "Cost": 0}
    for task in config.tasks:
        changes = compare(found, [task], HELD, RECALL, CODEX)
        per_task[task] = changes
        for metric, value in changes.items():
            macros[f"Main{name(task)}{metric}Change"] = signed(value)
        made = {h: pooled(found, [task], HELD, h) for h in (CODEX, RECALL)}
        for label, harness in (("Codex", CODEX), ("Recall", RECALL)):
            macros[f"Main{name(task)}{label}Right"] = f"{sum(map(right, made[harness]))}/{len(made[harness])}"
            for metric, get in METRICS.items():
                value = mean(map(get, made[harness]))
                macros[f"Main{name(task)}{label}{metric}"] = f"{value:.4f}" if metric == "Cost" else f"{value:.1f}" if metric in ("Calls", "Seconds") else f"{value:,.0f}"
            baseline_rows.setdefault(task, []).append(made[harness])
        # Whether every repeat moves the same way: the change of each repeat on its own, for this task.
        for metric in ("Output", "Seconds", "Cost"):
            per = by_repeat(found, [task], HELD, RECALL, CODEX, metric)
            stable[metric] += all(v < 0 for v in per)
        rows.append((task, [changes[m] for m in ("Calls", "Output", "Seconds", "Cost")], macros[f"Main{name(task)}CodexRight"], macros[f"Main{name(task)}RecallRight"]))
    for metric in ("Calls", "Output", "Seconds", "Cost"):
        macros[f"MainTasksLower{metric}"] = sum(per_task[t][metric] < 0 for t in config.tasks)
    for metric, count in stable.items():
        macros[f"MainTasksLower{metric}EveryRepeat"] = count

    # The learning curve: the change on each case k, with the memory built from the cases before it.
    curve = {}
    for case in HELD:
        curve[case] = compare(found, config.tasks, [case], RECALL, CODEX)
        for metric, value in curve[case].items():
            macros[f"Case{name(case)}{metric}Change"] = signed(value)
        step = manifest["memory"][case]
        macros[f"Case{name(case)}Entries"], macros[f"Case{name(case)}Programs"] = step["entries"], step["programs"]
        macros[f"Case{name(case)}Candidates"], macros[f"Case{name(case)}Pairs"] = f"{step['candidates']:,}", f"{step['pairs']:,}"

    # The first attempt: pi, pi-recall (LSH gate) and pi-recall-always, on recurring (001-005) and new (006-010) requests.
    for split, cases in (("Seen", SEEN), ("Held", HELD)):
        for arm in PI_ARMS[1:]:
            for metric, value in compare(found, config.tasks, cases, arm, PI_ARMS[0]).items():
                macros[f"Pi{split}{name(arm)}{metric}Change"] = signed(value)
        for arm in PI_ARMS:
            made = pooled(found, config.tasks, cases, arm)
            macros[f"Pi{split}{name(arm)}Right"], macros[f"Pi{split}{name(arm)}Runs"] = sum(map(right, made)), len(made)
        lower = [t for t in config.tasks if compare(found, [t], cases, PI_ARMS[1], PI_ARMS[0]).get("Cost", 0) < 0]
        macros[f"Pi{split}TasksCheaper"] = len(lower)

    # How much the tasks differ: plain codex's mean tool calls per run, per task, over all its counted runs.
    calls = [mean(r["efficiency"]["tool_calls"] for c in SEEN + HELD for r in found.get((t, c, CODEX), [])) for t in config.tasks]
    macros["CodexAvgCallsMin"], macros["CodexAvgCallsMax"] = f"{min(calls):.1f}", f"{max(calls):.1f}"
    # The first attempt's gate, as pi-recall's server sets it.
    server = (ROOT / "harnesses" / "pi-recall" / "recall_server.py").read_text(encoding="utf-8")
    bands, rows_, same = re.search(r"BANDS, ROWS, SAME = (\d+), (\d+), ([\d.]+)", server).groups()
    macros.update({"GateBands": bands, "GateRows": rows_, "GateThreshold": same})

    # The memory: MinHash's estimates on the final library, and the LSH settings.
    book = json.loads((ROOT / "harnesses" / RECALL / "library.json").read_text(encoding="utf-8"))
    entries = book["entries"]
    for task in config.tasks:
        macros[f"Library{name(task)}Entries"] = sum(e["task"] == task for e in entries)
    macros.update({"KHashes": book["k"], "LibraryEntries": len(entries), "DedupBands": build_library.BANDS,
                   "DedupRows": build_library.ROWS, "DedupThreshold": build_library.SAME})
    # Over every verified program before deduplication (the memory's entries are near-duplicate-free by construction).
    programs = build_library.harvest(11)
    sets = [build_library.shingles(build_library.structure(p["script"]), 5) for p in programs]
    sigs = [build_library.signature(s) for s in sets]
    pairs = [(len(sets[i] & sets[j]) / len(sets[i] | sets[j]), build_library.similarity(sigs[i], sigs[j]))
             for i in range(len(programs)) for j in range(i + 1, len(programs)) if programs[i]["skill"] == programs[j]["skill"]]
    macros["VerifiedPrograms"] = f"{len(programs):,}"
    macros["MinHashPairs"] = f"{len(pairs):,}"
    macros["MinHashMeanError"] = f"{mean(abs(est - exact) for exact, est in pairs):.3f}"
    macros["MinHashBelowHalf"] = f"{100 * sum(exact < 0.5 for exact, _ in pairs) / len(pairs):.0f}"

    (HERE / "results.tex").write_text("\n".join(f"\\newcommand{{\\{k}}}{{{v}}}" for k, v in macros.items()) + "\n", encoding="utf-8")
    table = ["\\begin{center}\\small", "\\begin{tabular}{lrrrrcc}\\toprule",
             "Task & Calls & Output & Latency & Cost & codex right & codex-recall right \\\\\\midrule"]
    table += [f"\\texttt{{{task}}} & " + " & ".join(f"{signed(v)}\\%" for v in values) + f" & {a} & {b} \\\\" for task, values, a, b in rows]
    table += ["\\bottomrule\\end{tabular}\\end{center}"]
    (HERE / "results_tasks.tex").write_text("\n".join(table) + "\n", encoding="utf-8")
    # The baseline's own numbers and codex-recall's, per task: means per run over cases 006-010.
    table = ["\\begin{center}\\small", "\\begin{tabular}{l rrrr rrrr}\\toprule",
             " & \\multicolumn{4}{c}{codex (baseline)} & \\multicolumn{4}{c}{codex-recall} \\\\",
             "Task & Calls & Output & Latency (s) & Cost (\\$) & Calls & Output & Latency (s) & Cost (\\$) \\\\\\midrule"]
    for task, (base, new) in baseline_rows.items():
        cells = [f"{mean(r['efficiency']['tool_calls'] for r in xs):.1f} & {mean(r['efficiency']['tokens']['output'] for r in xs):,.0f} & "
                 f"{mean(r['efficiency']['seconds']['total'] for r in xs):.1f} & {mean(r['efficiency']['cost_usd'] for r in xs):.4f}" for xs in (base, new)]
        table.append(f"\\texttt{{{task}}} & " + " & ".join(cells) + " \\\\")
    table += ["\\bottomrule\\end{tabular}\\end{center}"]
    (HERE / "results_baseline.tex").write_text("\n".join(table) + "\n", encoding="utf-8")

    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    xs = [int(case) for case in HELD]
    for metric, label in (("Output", "output tokens"), ("Seconds", "latency"), ("Cost", "cost"), ("Calls", "tool calls")):
        ax.plot(xs, [curve[c][metric] for c in HELD], marker="o", label=label)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_xlabel("case (memory: all earlier cases)")
    ax.set_ylabel("change vs codex (%)")
    ax.set_xticks(xs)
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(HERE / "curve.pdf")

    fig, ax = plt.subplots(figsize=(7, 2.8))
    for offset, metric, label in ((-0.2, "Output", "output tokens"), (0.2, "Cost", "cost")):
        ax.bar([i + offset for i in range(len(config.tasks))], [per_task[t][metric] for t in config.tasks], 0.4, label=label)
    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_xticks(range(len(config.tasks)), config.tasks, rotation=30, ha="right", fontsize=7)
    ax.set_ylabel("codex-recall vs codex (%)")
    ax.set_title(f"new requests (cases 006-010), {short(config.models[0])}", fontsize=8)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(HERE / "change.pdf")

    fig, (left, right_ax) = plt.subplots(1, 2, figsize=(7, 2.8))
    s = [i / 100 for i in range(101)]
    left.plot(s, [1 - (1 - x ** build_library.ROWS) ** build_library.BANDS for x in s], label=f"b={build_library.BANDS}, r={build_library.ROWS}")
    left.axvline(build_library.SAME, color="gray", linestyle=":", linewidth=0.8)
    left.set_xlabel("Jaccard similarity of two programs")
    left.set_ylabel("P(candidate pair)")
    left.legend(fontsize=7)
    right_ax.scatter([e for e, _ in pairs], [m for _, m in pairs], s=3, alpha=0.4)
    right_ax.plot([0, 1], [0, 1], color="black", linewidth=0.6)
    right_ax.set_xlabel("exact Jaccard")
    right_ax.set_ylabel(f"MinHash estimate (k={build_library.K})")
    fig.tight_layout()
    fig.savefig(HERE / "lsh.pdf")
    print(f"wrote results.tex, results_tasks.tex, curve.pdf, change.pdf and lsh.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
