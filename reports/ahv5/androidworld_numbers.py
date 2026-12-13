"""The AndroidWorld numbers, tables and figure of report sections 3-9, from the run files in androidworld/.

    uv run --with matplotlib reports/ahv5/androidworld_numbers.py

androidworld/<run>.csv are the benchmark_tasks.csv files of the M3A runs in https://github.com/jwlieb/android_world
(benchmarks/baselines/ and benchmarks/results/, commit 51aefd3), one row per episode. It writes, beside itself,
aw_numbers.tex (a macro for every AndroidWorld number the report states), aw_tables.tex and aw_plot.pdf. As in that
repository's scripts/compare_runs.py, errored episodes are left out; input tokens per step is the sum of input tokens
over the sum of steps.
"""

import csv
import re
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = HERE / "androidworld"
LONG = {"ExpenseAddMultiple", "SimpleCalendarAddOneEventRelativeDay"}

# (macro key, label, flags, run file for the 10-task subset, run file for the long tasks or None)
VARIANTS = [
    ("Base", "Baseline", "none", "m3a_flashlite_subset10", "m3a_flashlite_long2"),
    ("A", "A: compact elements", "--m3a_compact_elements", "compact_subset10", "compact_long2"),
    ("B", "B: lean summary", "--m3a_lean_summary", "lean_subset10", "lean_long2"),
    ("C", "C: merged summary", "--m3a_merged_summary", "merged_subset10_long2", "merged_subset10_long2"),
    ("H", "History window 5", "--m3a_history_window=5", None, "history5_long2"),
    ("AB", "A+B", "A and B flags", "combo_ab_subset10", "combo_ab_long2"),
    ("AC", "A+C", "A and C flags", "combo_ac_subset10", "combo_ac_long2"),
]
TRIALS = {
    "Base": ["m3a_flashlite_subset10", "baseline_trial2_subset10", "baseline_trial3_subset10"],
    "AC": ["combo_ac_subset10", "combo_ac_trial2_subset10", "combo_ac_trial3_subset10"],
}
DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()


def episodes(run: str, long: bool) -> list[dict]:
    with open(DATA / f"{run}.csv", newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["error"] != "True"]
    return [r for r in rows if (r["task"] in LONG) == long]


def stats(rows: list[dict]) -> dict[str, float]:
    steps = sum(float(r["steps"]) for r in rows)
    return {
        "episodes": len(rows),
        "right": round(sum(float(r["success"]) for r in rows)),
        "per_step": sum(float(r["input_tokens"]) for r in rows) / steps,
        "per_episode": mean(float(r["total_tokens"]) for r in rows),
        "calls_per_step": sum(float(r["llm_calls"]) for r in rows) / steps,
        "steps": steps / len(rows),
    }


def name(*parts: str) -> str:
    return "".join(re.sub(r"\d", lambda d: DIGITS[int(d.group())], p) for p in parts)


def change(new: float, old: float) -> str:
    return f"{100 * (new - old) / old:+.0f}".replace("-", "$-$")


def main() -> None:
    macros: dict[str, str] = {}
    table: dict[str, dict[str, dict]] = {"Subset": {}, "Long": {}}
    for key, _, _, subset, long in VARIANTS:
        for part, run in (("Subset", subset), ("Long", long)):
            if run is None:
                continue
            s = stats(episodes(run, part == "Long"))
            table[part][key] = s
            base = table[part]["Base"]
            macros |= {
                name(part, key, "Right"): f"{s['right']}/{s['episodes']}",
                name(part, key, "PerStep"): f"{s['per_step']:,.0f}",
                name(part, key, "PerEpisode"): f"{s['per_episode'] / 1000:,.1f}k",
                name(part, key, "Steps"): f"{s['steps']:.1f}",
                name(part, key, "CallsPerStep"): f"{s['calls_per_step']:.2f}",
                name(part, key, "PerStepChange"): change(s["per_step"], base["per_step"]),
                name(part, key, "PerEpisodeChange"): change(s["per_episode"], base["per_episode"]),
            }

    base = episodes("m3a_flashlite_subset10", False)
    share = sum(float(r["output_tokens"]) for r in base) / sum(float(r["total_tokens"]) for r in base)
    macros["SubsetBaseOutputShare"] = f"{100 * share:.1f}"

    trials = {key:[stats(episodes(run, False)) for run in runs] for key, runs in TRIALS.items()}
    for key, made in trials.items():
        for metric, fmt in (("right", "{:.1f}"), ("per_step", "{:,.0f}"), ("per_episode", "{:,.1f}")):
            values = [t[metric] / (1000 if metric == "per_episode" else 1) for t in made]
            label = {"right": "Right", "per_step": "PerStep", "per_episode": "PerEpisode"}[metric]
            macros[name("Trials", key, label, "Mean")] = fmt.format(mean(values))
            macros[name("Trials", key, label, "Sd")] = fmt.format(stdev(values))
            macros[name("Trials", key, label, "Min")] = fmt.format(min(values)).removesuffix(".0")
            macros[name("Trials", key, label, "Max")] = fmt.format(max(values)).removesuffix(".0")
        spread = max(t["per_step"] for t in made) / min(t["per_step"] for t in made) - 1
        macros[name("Trials", key, "PerStepSpread")] = f"{100 * spread:.1f}"
    for metric, label in (("per_step", "PerStep"), ("per_episode", "PerEpisode")):
        new, old = mean(t[metric] for t in trials["AC"]), mean(t[metric] for t in trials["Base"])
        macros[name("Trials", label, "Change")] = f"{100 * (new - old) / old:+.1f}".replace("-", "$-$")
    macros["TrialsRightChange"] = f"{mean(t['right'] for t in trials['AC']) - mean(t['right'] for t in trials['Base']):+.1f}"

    # Per task, episodes right over the three trials (2 repeats each).
    per_task: dict[str, dict[str, int]] = {}
    for key, runs in TRIALS.items():
        for run in runs:
            for r in episodes(run, False):
                per_task.setdefault(r["task"], {}).setdefault(key, 0)
                per_task[r["task"]][key] += round(float(r["success"]))
    for task, counts in per_task.items():
        for key, right in counts.items():
            macros[name("Trials", key, task)] = f"{right}/6"

    (HERE / "aw_numbers.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in macros.items()), encoding="utf-8")
    write_tables(table, trials, per_task)
    figure(table, trials)
    print(f"wrote aw_numbers.tex, aw_tables.tex and aw_plot.pdf in {HERE}")


def write_tables(table: dict, trials: dict, per_task: dict) -> None:
    labels = {key: label for key, label, *_ in VARIANTS}
    out = []
    for part, caption, extra in (("Subset", "10-task subset (20 episodes per run)", "Calls/step"),
                                 ("Long", "Long tasks (4 episodes per run)", "Steps/episode")):
        base = table[part]["Base"]
        out += [f"\\paragraph{{{caption}.}}", "\\begin{center}\\small", "\\begin{tabular}{lcrrrr}\\toprule",
                f"Run & Right & Input tokens/step & Change & Tokens/episode & {extra} \\\\\\midrule"]
        for key, s in table[part].items():
            last = f"{s['calls_per_step']:.2f}" if part == "Subset" else f"{s['steps']:.1f}"
            delta = "" if key == "Base" else f"{change(s['per_step'], base['per_step'])}\\%"
            out.append(f"{labels[key]} & {s['right']}/{s['episodes']} & {s['per_step']:,.0f} & {delta} & {s['per_episode'] / 1000:,.1f}k & {last} \\\\")
        out += ["\\bottomrule\\end{tabular}\\end{center}"]
    out += ["\\paragraph{Three trials on the subset.}", "\\begin{center}\\small", "\\begin{tabular}{lcrrrr}\\toprule",
            "Run & Trial & Right & Input tokens/step & Tokens/episode & Steps/episode \\\\\\midrule"]
    for key, made in trials.items():
        for i, s in enumerate(made, 1):
            out.append(f"{labels[key]} & {i} & {s['right']}/{s['episodes']} & {s['per_step']:,.0f} & {s['per_episode'] / 1000:,.1f}k & {s['steps']:.1f} \\\\")
        if key == "Base":
            out.append("\\midrule")
    out += ["\\bottomrule\\end{tabular}\\end{center}",
            "\\paragraph{Episodes right per task over the three trials.}", "\\begin{center}\\small",
            "\\begin{tabular}{lcc}\\toprule", "Task & Baseline & A+C \\\\\\midrule"]
    out += [f"{task} & {c['Base']}/6 & {c['AC']}/6 \\\\" for task, c in sorted(per_task.items())]
    out += ["\\bottomrule\\end{tabular}\\end{center}"]
    (HERE / "aw_tables.tex").write_text("\n".join(out) + "\n", encoding="utf-8")


def figure(table: dict, trials: dict) -> None:
    """Input tokens per step and episodes right, by run, on the subset and the long tasks; the subset's baseline and
    A+C bars are the mean of three trials, with each trial as a dot."""
    keys = [key for key, *_ in VARIANTS]
    labels = ["Baseline", "A", "B", "C", "Hist. 5", "A+B", "A+C"]
    colors = {"Subset": "#2a78d6", "Long": "#eb6834"}
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 4.6), sharex=True)
    width = 0.38
    for j, part in enumerate(("Subset", "Long")):
        xs, steps, right = [], [], []
        for i, key in enumerate(keys):
            if key not in table[part]:
                continue
            s = table[part][key]
            per_step, share = s["per_step"], 100 * s["right"] / s["episodes"]
            if part == "Subset" and key in trials:
                per_step = mean(t["per_step"] for t in trials[key])
                share = mean(100 * t["right"] / t["episodes"] for t in trials[key])
                x = i + (j - 0.5) * width
                top.scatter([x] * 3, [t["per_step"] for t in trials[key]], s=10, color="#0b0b0b", zorder=3)
                bottom.scatter([x] * 3, [100 * t["right"] / t["episodes"] for t in trials[key]], s=10, color="#0b0b0b", zorder=3)
            xs.append(i + (j - 0.5) * width)
            steps.append(per_step)
            right.append(share)
        label = "10-task subset (20 episodes)" if part == "Subset" else "Long tasks (4 episodes)"
        top.bar(xs, steps, width * 0.94, color=colors[part], label=label)
        bottom.bar(xs, right, width * 0.94, color=colors[part])
    top.set_ylabel("Input tokens per step")
    bottom.set_ylabel("Episodes right (%)")
    bottom.set_ylim(0, 100)
    bottom.set_xticks(range(len(keys)), labels, fontsize=9)
    top.legend(fontsize=8, frameon=False, ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    for ax in (top, bottom):
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", color="#e0e0e0", linewidth=0.6)
        ax.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(HERE / "aw_plot.pdf")


if __name__ == "__main__":
    main()
