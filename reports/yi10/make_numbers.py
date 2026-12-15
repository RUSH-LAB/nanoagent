"""Yuri's copy of yt52/make_numbers.py: the same numbers for Yuri's five tasks only, every macro prefixed with
"Yuri" so that they never clash with the team's numbers.tex, cost per right run, runs right per repeat, how each run read the skill,
Task 0 tables that count failed runs by kind (the full
list goes to failures.tex, for an appendix), plus runs right per task (e.g.
\\YuriConceptTrendShiftClaudeLshGptOssOneTwoZeroBRight).

The report's numbers, Task 0 tables and main figure, from the current runs in outputs/.

    uv run --with matplotlib reports/<NetID>/make_numbers.py

It reads report.yaml beside it (overrides as key=value after the script) and writes, beside it, numbers.tex (a macro for
every number the report states), task0.tex (one table per task) and main_plot.pdf. A run counts when it is of its task's
current code and the benchmark's current version, as in ./run.sh view. Every case of every task needs at least one such
run on every harness and model listed, or the script fails naming the first missing one. A run that ended in an error
(a 429 from the provider, say) is a failure, with its error as the reason.
"""

import json
import re
import sys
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

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text).replace("<", r"\textless{}").replace(">", r"\textgreater{}")


def short(model: str) -> str:
    return model.split("/")[-1]


def runs(config: ReportConfig) -> dict[tuple[str, str, str], list[dict]]:
    """Each (task, harness, model)'s current runs, failing unless every case of the task has one."""
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    found: dict[tuple[str, str, str, str], list[dict]] = {}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        result = json.loads(path.read_text(encoding="utf-8"))
        result["folder"] = path.parent  # Yuri's addition: to read the transcript (how the skill was loaded)
        run = result["run"]
        if run["benchmark_version"] == version and hashes.get(run["task"]) == run["task_code_hash"]:
            found.setdefault((run["task"], run["case"], run["harness"], run["model"]), []).append(result)
    grouped: dict[tuple[str, str, str], list[dict]] = {}
    for task in config.tasks:
        for harness in config.harnesses:
            for model in config.models:
                grouped[task, harness, model] = []
                for case in plugins.use_cases(task):
                    if not (made := found.get((task, case.id, harness, model))):
                        raise SystemExit(f"outputs/ has no current run of {task} case {case.id} on {harness} and {model}: run it with ./run.sh sweep first")
                    grouped[task, harness, model] += made
    return grouped


def loaded(result: dict) -> str:
    """How a run first read the skill, from its transcript: "find_skill" (the claude-lsh tool), "Skill" (Claude Code's
    built-in Skill tool), "cat" (a shell command reading a SKILL.md) or "none"."""
    path = result["folder"] / "transcript.json"
    entries = json.loads(path.read_text(encoding="utf-8"))["entries"] if path.exists() else []
    for entry in entries:
        if entry["type"] != "assistant_tool_call":
            continue
        name, arguments = entry["content"]["name"], json.dumps(entry["content"].get("arguments", {}))
        if name.endswith("find_skill"):
            return "find_skill"
        if name == "Skill":
            return "Skill"
        if "SKILL.md" in arguments:
            return "cat"
    return "none"


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def provider_error(text: str) -> str:
    """An OpenRouter error as its status, provider and the provider's own message, without the raw JSON (which has no
    spaces, so it would run off the page) and without request or account ids."""
    m = re.match(r"OpenRouter answered \S+ \S+ with (\d+): (\{.*\})\s*$", text, re.S)
    if not m:
        return text
    try:
        body = json.loads(m.group(2))
    except ValueError:
        return f"OpenRouter answered with HTTP {m.group(1)}"
    meta = body.get("metadata") or body.get("error", {}).get("metadata") or {}
    raw = meta.get("raw") or body.get("error", {}).get("message") or ""
    try:
        raw = json.loads(raw)["error"]["message"]
    except (ValueError, TypeError, KeyError):
        pass
    raw = re.sub(r"\s+", " ", re.sub(r"https?://\S+", "", str(raw))).strip()
    raw = re.split(r"(?<=\.) ", raw)[0].rstrip(".:, ")
    provider = meta.get("provider_name")
    return f"OpenRouter answered with HTTP {m.group(1)}" + (f" from {provider}" if provider else "") + (f": {raw}" if raw else "")


def why(result: dict) -> str:
    """The verifier's reason or the harness's error; a provider's raw error is shortened (provider_error), which also
    leaves out the OpenRouter account id ("user_id") and request ids."""
    text = result["result"]["error"] if result["result"]["error"] is not None else result["result"]["check"]["reason"]
    text = provider_error(text)
    return re.sub(r'\\*"user_id\\*"\s*:\s*\\*"[^"\\]*\\*"\s*,?', "", text)


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, mean tokens and seconds per run, and total cost."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "cached": mean(t["cached_input"] for t in tokens),
        "input": mean(t["input"] for t in tokens),
        "output": mean(t["output"] for t in tokens),
        "seconds": mean(r["efficiency"]["seconds"]["total"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def numbers(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """For each harness and model over all the tasks, e.g. \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, its
    stats; then \\TotalRuns and \\TotalCost of every run counted."""
    lines = []
    for harness in config.harnesses:
        for model in config.models:
            s = stats([r for task in config.tasks for r in grouped[task, harness, model]])
            values = {"Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.0f}", "Input": f"{s['input']:,.0f}",
                      "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Cost": f"{s['cost']:.2f}"}
            lines += [f"\\newcommand{{\\Yuri{macro(harness, short(model))}{key}}}{{{value}}}" for key, value in values.items()]
    for harness in config.harnesses:  # Yuri's addition: cost per right run, runs right per repeat, how the skill was read
        for model in config.models:
            made = [r for task in config.tasks for r in grouped[task, harness, model]]
            s = stats(made)
            name = f"Yuri{macro(harness, short(model))}"
            lines.append(f"\\newcommand{{\\{name}CostPerRight}}{{{s['cost'] / s['right'] if s['right'] else float('nan'):.4f}}}")
            by_case: dict[tuple[str, str], list[dict]] = {}
            for r in made:
                by_case.setdefault((r["run"]["task"], r["run"]["case"]), []).append(r)
            for i, word in enumerate(["One", "Two", "Three"]):
                ordered = [sorted(v, key=lambda r: r["run"]["started_at"]) for v in by_case.values()]
                lines.append(f"\\newcommand{{\\{name}Repeat{word}Right}}{{{sum(right(v[i]) for v in ordered if len(v) > i)}}}")
            tools = [loaded(r) for r in made]
            for key, word in [("find_skill", "FindSkill"), ("Skill", "SkillTool"), ("cat", "CatSkill"), ("none", "NoSkill")]:
                lines.append(f"\\newcommand{{\\{name}{word}Runs}}{{{tools.count(key)}}}")
    for task in config.tasks:  # Yuri's addition: runs right per task, for the per-task paragraph of Section 8
        for harness in config.harnesses:
            for model in config.models:
                s = stats(grouped[task, harness, model])
                lines += [f"\\newcommand{{\\Yuri{macro(task, harness, short(model))}Right}}{{{s['right']}}}",
                          f"\\newcommand{{\\Yuri{macro(task, harness, short(model))}Runs}}{{{s['runs']}}}"]
    every = [r for made in grouped.values() for r in made]
    lines += [f"\\newcommand{{\\YuriTotalRuns}}{{{len(every)}}}", f"\\newcommand{{\\YuriTotalCost}}{{{sum(r['efficiency']['cost_usd'] for r in every):.2f}}}"]
    return "\n".join(lines) + "\n"


def kind(result: dict) -> str:
    """How a failed run failed: "error" (the harness or the provider: a timeout, a 429), "none" (no answer: no
    <answer> block, or the file to save is missing) or "wrong" (an answer with a wrong value)."""
    if result["result"]["error"] is not None:
        return "error"
    reason = result["result"]["check"]["reason"]
    return "none" if "no <answer>" in reason or "was not saved" in reason else "wrong"


def plain(text: str) -> str:
    """A reason in plain LaTeX text: special characters (backslashes and bars too) escaped, straight quotes kept
    straight."""
    text = tex(text.replace("\\", "\x00").replace("|", "\x01"))
    return text.replace("\x00", "\\textbackslash{}").replace("\x01", "\\textbar{}").replace("'", "\\textquotesingle{}")


def shape(reason: str) -> str:
    """A reason with its values blanked out, so that the same mistake on different cases groups together."""
    reason = reason.split("; the answer is")[0].split("; the gaps are")[0]

    def blank(match: re.Match) -> str:  # a quoted answer line keeps its label ("Papers:"), values become "..."
        label = re.match(r"\[*'([A-Z][a-z]+:)", match.group())
        return f"'{label.group(1)} ...'" if label else "..."

    return re.sub(r"\d+(\.\d+)?", "N", re.sub(r"\[*'[^']*'\]*", blank, reason))


def brief(reason: str) -> str:
    """A reason without the full expected answer that follows it, cut to 120 characters."""
    head = reason.split("; the answer is")[0].split("; the gaps are")[0] or reason
    return head if len(head) <= 120 else head[:117] + " ..."


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> tuple[str, str]:
    """Yuri's version. One table per task: a row per model and harness with the mean of each measurement, the runs
    right and the failed runs by kind; under it the three commonest wrong-answer mistakes with how often they occur
    and one example. Second, for an appendix, every failed run: runs of one model and harness that failed for the same reason share a
    line, with how many runs and which cases."""
    parts, appendix = [], []
    for task in config.tasks:
        rows, wrong, every = [], {}, {}
        for model in config.models:
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                s = stats(made)
                kinds = [kind(r) for r in made if not right(r)]
                rows.append(f"{tex(short(model))} & {tex(harness)} & {s['cached']:,.0f} & {s['input']:,.0f} & {s['output']:,.0f}"
                            f" & {s['right']}/{s['runs']} & {kinds.count('none')} & {kinds.count('wrong')} & {kinds.count('error')}"
                            f" & {s['seconds']:.1f} \\\\")
                for r in made:
                    if right(r):
                        continue
                    every.setdefault((short(model), harness, why(r)), []).append(r["run"]["case"])
                    if kind(r) == "wrong":
                        wrong.setdefault(shape(why(r)), []).append(why(r))
        common = sorted(wrong.items(), key=lambda item: (-len(item[1]), item[0]))[:3]
        parts += [
            "\\needspace{0.3\\textheight}",  # the heading stays on the page of its table
            f"\\paragraph{{{tex(task)}.}}",
            "\\begin{center}\\small\\resizebox{\\linewidth}{!}{%",
            "\\begin{tabular}{llrrrcrrrr}\\toprule",
            " & & & & & & \\multicolumn{3}{c}{Failed runs} & \\\\\\cmidrule(lr){7-9}",
            "Model & Harness & Cached & Input (incl.\\ cached) & Output & Right & No answer & Wrong & Error & Latency (s) \\\\\\midrule",
            *rows,
            "\\bottomrule\\end{tabular}}\\end{center}",
            "\\noindent Commonest wrong answers: " + ("; ".join(
                f"{len(examples)}$\\times$, e.g.\\ \\emph{{{plain(brief(examples[0]))}}}"
                for _, examples in common) if common else "none") + ". Every failed run is listed in the appendix.\n",
        ]
        appendix += ["\\needspace{6\\baselineskip}", f"\\paragraph{{{tex(task)}.}}", "\\begin{itemize}\\itemsep0pt\\small"]
        appendix += [f"\\item {tex(m)}, {tex(h)}, {len(cases)} run{'s' if len(cases) > 1 else ''} (case"
                     f"{'s' if len(set(cases)) > 1 else ''} {', '.join(sorted(set(cases)))}): {plain(reason)}"
                     for (m, h, reason), cases in every.items()] or ["\\item none"]
        appendix += ["\\end{itemize}"]
    return "\n".join(parts), "\n".join(appendix) + "\n"


def figure(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> None:
    """The share of runs right and the mean input tokens per run, by task, a bar per harness, on the first model."""
    model = config.models[0]
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(7, 4.4), sharex=True)
    width = 0.8 / len(config.harnesses)
    for i, harness in enumerate(config.harnesses):
        xs = [t + (i - (len(config.harnesses) - 1) / 2) * width for t in range(len(config.tasks))]
        s = [stats(grouped[task, harness, model]) for task in config.tasks]
        top.bar(xs, [100 * x["right"] / x["runs"] for x in s], width, label=harness)
        bottom.bar(xs, [x["input"] for x in s], width)
    top.set_ylabel("Runs right (%)")
    bottom.set_ylabel("Input tokens per run")
    bottom.set_xticks(range(len(config.tasks)), config.tasks, rotation=20, ha="right", fontsize=8)
    top.set_ylim(0, 100)
    # The legend sits above the plot, outside the axes, so it never covers a bar.
    top.legend(fontsize=7, ncol=len(config.harnesses), loc="lower center", bbox_to_anchor=(0.5, 1.0),
               frameon=False, columnspacing=1.0, handlelength=1.2)
    fig.suptitle(model, fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "main_plot.pdf", bbox_inches="tight")


def main(config: ReportConfig) -> None:
    grouped = runs(config)
    (HERE / "numbers.tex").write_text(numbers(config, grouped), encoding="utf-8")
    tables, failures = task0(config, grouped)
    (HERE / "task0.tex").write_text(tables, encoding="utf-8")
    (HERE / "failures.tex").write_text(failures, encoding="utf-8")
    figure(config, grouped)
    print(f"wrote numbers.tex, task0.tex, failures.tex and main_plot.pdf in {HERE}")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
