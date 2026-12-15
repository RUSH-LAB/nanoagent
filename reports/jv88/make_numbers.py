"""The report's numbers, tables and figures, from the current runs in outputs/.

    uv run --with matplotlib reports/jv88/make_numbers.py

Adapted from announcement/report-template/make_numbers.py, which counts every current run of a harness and so would take
all three trials of pi for Task 0. This copy reads report.yaml beside it (overrides as key=value after the script) and
keeps two inventories apart: Task 0, the first run of every case on every reference harness and model, and the comparison,
every trial of its three configurations on its one model. The baseline's first trial belongs to both. A run counts when it
is of its task's current code, the benchmark's current version and its harness's current version, and the script fails
unless every case has exactly as many as the report counts. A run that ended in an error is a failure, with its error as
the reason. Every measurement is result.json's. It writes, beside it:

    numbers.tex         a macro for every number the report may state
    failure_numbers.tex macros of the exploratory analysis of why Task 0 runs failed, apart from the official outcomes
    task0.tex           Task 0: one table per task, then every failed run with its whole reason
    task0_notes.tex     Task 0: model calls recorded against answered, and every run made again after a suspension
    comparison.tex      the comparison: configurations, effect sizes, 95% intervals, correctness, predictions, tasks
    secondary.tex       the comparison's secondary measurements
    stability.tex       every trial on its own, and the spread between and within cases
    sensitivity.tex     the comparison on other selections of its runs, and what was added after the results were known
    main_plot.pdf       runs right, model calls and input tokens by task and configuration
    paired_plot.pdf     the paired differences of model calls and input tokens with their 95% intervals

The statistics are those of the methodology frozen before the first run of a variant: a case's trials are averaged first,
a contrast pairs the same cases, and an interval resamples whole cases.
"""

import csv
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from statistics import fmean, median, stdev, variance

import matplotlib.pyplot as plt
from omegaconf import MISSING
from slimconfig import Config, load_config

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))

import plugins  # noqa: E402
import run as benchmark  # noqa: E402

DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()
# An OpenRouter account's identifier, which a refused request's error holds. The field name user_id is no match.
ACCOUNT = re.compile(r"user_[A-Za-z0-9]{16,}")
ESCAPES = {"\\": r"\textbackslash{}", "<": r"\textless{}", ">": r"\textgreater{}", "|": r"\textbar{}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "'": r"\textquotesingle{}", "`": r"\textasciigrave{}"}
# The verifiers' reasons for a final reply without an answer block, and how the one for a missing output file ends.
NO_BLOCK = {"the final reply has no <answer> ... </answer> block", "no <answer> block in the final reply"}
NO_FILE = "is missing from the working folder"
PRIMARY = {"calls": "Model calls", "input": "Input tokens"}
SECONDARY = {"cached": "Cached input tokens", "uncached": "Uncached input tokens", "output": "Output tokens", "cost": "Cost", "seconds": "Latency (s)", "tools": "Tool calls"}
MEASURES = PRIMARY | SECONDARY

Row = dict[str, object]


@dataclass
class Comparison(Config):
    model: str = MISSING
    baseline: str = MISSING
    prompt: str = MISSING
    tool: str = MISSING
    tool_name: str = MISSING
    trials: int = MISSING
    resamples: int = MISSING
    seed: int = MISSING
    tolerance: int = MISSING
    searched: list[str] = MISSING
    long_run: int = MISSING

    @property
    def harnesses(self) -> list[str]:
        return [self.baseline, self.prompt, self.tool]

    @property
    def contrasts(self) -> list[tuple[str, str]]:
        """The hypothesis, the instruction alone, and what the tool adds to the instruction."""
        return [(self.tool, self.baseline), (self.prompt, self.baseline), (self.tool, self.prompt)]


@dataclass
class Assembly(Config):
    """assembly.py's settings: the difficulty pilots' harness and model, the cases of the smoke runs and those the report
    describes one by one, and the folder of the JSON Schema Migration validation, private evidence outside the repository,
    which only that script reads."""
    pilot_harness: str = MISSING
    pilot_model: str = MISSING
    smoke: list[str] = MISSING
    described: list[str] = MISSING
    validation: str | None = MISSING


@dataclass
class ReportConfig(Config):
    tasks: list[str] = MISSING
    models: list[str] = MISSING
    harnesses: list[str] = MISSING
    unrecorded: list[str] = MISSING
    comparison: Comparison = field(default_factory=Comparison)
    assembly: Assembly = field(default_factory=Assembly)


# LaTeX ---------------------------------------------------------------------------------------------------------------


def macro(*parts: str) -> str:
    """A LaTeX macro name from names such as a harness's and a model's: letters only, digits spelled out."""
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    """The text as LaTeX prints it, character by character (a line break as a space), breakable after / _ and a comma."""
    escaped = re.sub(r"[\\<>|~^'`&%$#_{}]", lambda c: ESCAPES.get(c.group(), "\\" + c.group()), " ".join(text.split()))
    return re.sub(r"(?<=[/_,])(?=\S)", r"\\allowbreak{}", escaped).replace("--", "-{}-")


def short(model: str) -> str:
    return model.split("/")[-1]


def show(measure: str, value: float, signed: bool = False, decimals: int = 0) -> str:
    """A measurement or, signed, a difference of two; a count of tokens with so many decimals."""
    sign = r"\ensuremath{-}" if value < 0 else r"\ensuremath{+}" if signed and value > 0 else ""
    size = abs(value)
    return sign + (f"\\${size:.5f}" if measure == "cost" else f"{size:.2f}" if measure in ("calls", "seconds", "tools") else f"{size:,.{decimals}f}")


def middle(measure: str, value: float, signed: bool = False) -> str:
    """A median: of input tokens, the cached and the uncached alike, to one decimal, as it can be a half."""
    return show(measure, value, signed, int(measure in ("input", "cached", "uncached")))


def percent(share: float) -> str:
    return (r"\ensuremath{-}" if share < 0 else r"\ensuremath{+}") + f"{abs(share):.1%}".replace("%", r"\%")


def between(measure: str, span: tuple[float, float]) -> str:
    return f"{show(measure, span[0], True)} to {show(measure, span[1], True)}"


def against(contrast: tuple[str, str]) -> str:
    return f"{contrast[0]} $-$ {contrast[1]}"


def table(title: str, columns: str, head: list[str], rows: list[list[str] | str], numbered: bool = False) -> str:
    """A table with its title, kept on one page; a row given as text spans the table as a heading of those below it.
    A numbered table's title is its caption, which needs the caption package."""
    lines = [rf"\addlinespace\multicolumn{{{len(head)}}}{{@{{}}l}}{{\textit{{{row}}}}}\\" if isinstance(row, str) else " & ".join(row) + r" \\" for row in rows]
    heading = rf"\captionof{{table}}{{{title}.}}" if numbered else rf"\textbf{{{title}.}}\par\medskip"
    return "\n".join([r"\bigskip\noindent\begin{minipage}{\linewidth}", heading, r"\centering\footnotesize\setlength{\tabcolsep}{4pt}", rf"\begin{{tabular}}{{@{{}}{columns}@{{}}}}\toprule", " & ".join(head) + r" \\\midrule", *lines, r"\bottomrule\end{tabular}\end{minipage}\par\medskip", ""])


def note(text: str) -> str:
    """A small paragraph, to stand below a table."""
    return rf"{{\footnotesize\noindent {text}\par}}" + "\n"


# Runs ----------------------------------------------------------------------------------------------------------------


def runs(config: ReportConfig) -> dict[tuple[str, str, str, str], list[dict]]:
    """Each (task, case, harness, model)'s current runs by start, failing unless there are as many as the report counts:
    one for Task 0, and the comparison's trials for its configurations on its model."""
    c = config.comparison
    needed = {(harness, model): 1 for harness in config.harnesses for model in config.models} | {(harness, c.model): c.trials for harness in c.harnesses}
    version = plugins.benchmark_version()
    hashes = {task: plugins.task_code_hash(task) for task in config.tasks}
    versions = {harness: benchmark.harness_version(harness) for harness, _ in needed}
    found: dict[tuple[str, str, str, str], list[dict]] = defaultdict(list)
    for path in (ROOT / "outputs").glob("*/result.json"):
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if (run["harness"], run["model"]) in needed and (run["benchmark_version"], run["task_code_hash"], run["harness_version"]) == (version, hashes.get(run["task"]), versions[run["harness"]]):
            found[run["task"], run["case"], run["harness"], run["model"]].append(result | {"folder": path.parent})
    for task in config.tasks:
        for case in plugins.use_cases(task):
            for (harness, model), count in needed.items():
                if (made := len(found[task, case.id, harness, model])) != count:
                    raise SystemExit(f"outputs/ has {made} current runs of {task} case {case.id} on {harness} and {model}: the report counts {count}")
    return {key: sorted(made, key=lambda r: r["run"]["started_at"]) for key, made in sorted(found.items())}


def right(result: dict) -> bool:
    return result["result"]["error"] is None and result["result"]["check"]["correct"]


def outcome(result: dict) -> str:
    return "error" if result["result"]["error"] is not None else "right" if right(result) else "wrong"


def why(result: dict) -> str:
    """The whole reason of a failure, without the account's identifier."""
    reason = result["result"]["error"] if result["result"]["error"] is not None else result["result"]["check"]["reason"]
    return ACCOUNT.sub("[account identifier removed]", reason)


def failures(results: list[dict]) -> dict[str, int]:
    """The failed runs by their official outcome: ended in an error, or rejected by the verifier for a reply without an
    answer block, for a missing output file, or for what was answered."""
    def kind(r: dict) -> str:
        reason = why(r)
        return "Errors" if outcome(r) == "error" else "NoAnswerBlock" if reason in NO_BLOCK else "NoOutputFile" if reason.endswith(NO_FILE) else "AnswerRejected"

    kinds = Counter(kind(r) for r in results if not right(r))
    return {"Failures": kinds.total(), **{name: kinds[name] for name in ("NoAnswerBlock", "NoOutputFile", "AnswerRejected", "Errors")}}


def transcript(result: dict) -> dict:
    return json.loads((result["folder"] / "transcript.json").read_text(encoding="utf-8"))


def unknown_tool(result: dict) -> bool:
    """Whether the model asked for a tool the harness didn't offer it."""
    entries = transcript(result)["entries"]
    offered = {tool["function"]["name"] for entry in entries if entry["type"] == "tool_definitions" for tool in entry["content"]}
    return any(entry["type"] == "assistant_tool_call" and entry["content"]["name"] not in offered for entry in entries)


def stats(results: list[dict]) -> dict[str, float]:
    """Runs, runs right, mean tokens, seconds and model calls per run, median input tokens, and total cost."""
    tokens = [r["efficiency"]["tokens"] for r in results]
    return {
        "runs": len(results),
        "right": sum(map(right, results)),
        "cached": fmean(t["cached_input"] for t in tokens),
        "input": fmean(t["input"] for t in tokens),
        "median": median(t["input"] for t in tokens),
        "output": fmean(t["output"] for t in tokens),
        "seconds": fmean(r["efficiency"]["seconds"]["total"] for r in results),
        "calls": fmean(r["efficiency"]["model_calls"] for r in results),
        "cost": sum(r["efficiency"]["cost_usd"] for r in results),
    }


def trials(config: ReportConfig, found: dict[tuple[str, str, str, str], list[dict]]) -> list[Row]:
    """A row per run of the comparison: what it is, its measurements, its case's starting files, and whether its first
    model call used the added tool."""
    c = config.comparison
    rows = []
    for (task, case, harness, model), made in found.items():
        if model != c.model or harness not in c.harnesses:
            continue
        for trial, result in enumerate(made, 1):
            efficiency, tokens = result["efficiency"], result["efficiency"]["tokens"]
            first = any(entry["type"] == "assistant_tool_call" and entry["model_call"] == 1 and entry["content"]["name"] == c.tool_name for entry in transcript(result)["entries"])
            rows.append({
                "task": task, "key": (task, case), "harness": harness, "trial": trial, "right": int(right(result)), "error": result["result"]["error"] is not None,
                "input": tokens["input"], "cached": tokens["cached_input"], "uncached": tokens["input"] - tokens["cached_input"], "output": tokens["output"],
                "calls": efficiency["model_calls"], "tools": efficiency["tool_calls"], "seconds": efficiency["seconds"]["total"], "cost": efficiency["cost_usd"],
                "files": len(result["workspace"]["given"]), "first": first,
            })
    return rows


# Statistics of the frozen methodology --------------------------------------------------------------------------------


def of(rows: list[Row], harness: str) -> list[Row]:
    return [r for r in rows if r["harness"] == harness]


def case_means(rows: list[Row], harness: str, measure: str) -> dict[tuple[str, str], float]:
    by = defaultdict(list)
    for r in of(rows, harness):
        by[r["key"]].append(r[measure])
    return {key: fmean(values) for key, values in by.items()}


def matched(rows: list[Row], contrast: tuple[str, str], measure: str) -> list[tuple[float, float]]:
    """The case means of a contrast's two configurations, over the cases both have."""
    one, other = (case_means(rows, harness, measure) for harness in contrast)
    return [(one[key], other[key]) for key in sorted(one.keys() & other.keys())]


def interval(c: Comparison, statistic: Callable[..., float], *groups: list) -> tuple[float, float]:
    """The statistic's 95% interval over resamplings of whole cases, each group of cases drawn by itself."""
    rng = random.Random(c.seed)
    drawn = sorted(statistic(*[rng.choices(group, k=len(group)) for group in groups]) for _ in range(c.resamples))
    return drawn[int(0.025 * len(drawn))], drawn[int(0.975 * len(drawn)) - 1]


def change(pairs: list[tuple[float, float]]) -> float:
    return sum(one for one, _ in pairs) / sum(other for _, other in pairs) - 1


def effect(rows: list[Row], contrast: tuple[str, str], measure: str) -> dict[str, float]:
    pairs = matched(rows, contrast, measure)
    differences = [one - other for one, other in pairs]
    return {
        "difference": fmean(differences), "change": change(pairs), "median": median(differences),
        "fewer": sum(d < 0 for d in differences), "same": sum(d == 0 for d in differences), "more": sum(d > 0 for d in differences),
    }


def span(c: Comparison, rows: list[Row], contrast: tuple[str, str], measure: str) -> tuple[float, float]:
    return interval(c, fmean, [one - other for one, other in matched(rows, contrast, measure)])


def verdict(low: float, high: float) -> str:
    """Of a difference where less is better."""
    return "statistically supported improvement" if high < 0 else "evidence contradicting the hypothesis" if low > 0 else "inconclusive"


def by_files(c: Comparison, rows: list[Row], measure: str) -> dict:
    """The fourth prediction: what the tool's configuration saves per run in the cases that start with several files,
    against the cases that start with one, and the interval of the gap. It is judged on these savings; the share of the
    baseline's that a group saves describes them."""
    several = {r["key"] for r in rows if r["files"] > 1}
    tool, baseline = case_means(rows, c.tool, measure), case_means(rows, c.baseline, measure)
    groups = [sorted(keys) for keys in (several, tool.keys() - several)]
    many, one = ([baseline[key] - tool[key] for key in keys] for keys in groups)
    shares = [1 - sum(tool[key] for key in keys) / sum(baseline[key] for key in keys) for keys in groups]
    low, high = interval(c, lambda a, b: fmean(a) - fmean(b), many, one)
    said = "evidence contradicting the hypothesis" if high < 0 else "statistically supported improvement" if low > 0 and fmean(many) > 0 else "inconclusive"
    return {"many": fmean(many), "one": fmean(one), "shares": shares, "cases": (len(many), len(one)), "gap": fmean(many) - fmean(one), "span": (low, high), "verdict": said}


def late(rows: list[Row]) -> list[Row]:
    return [r for r in rows if r["trial"] > 1]


def selections(c: Comparison, rows: list[Row]) -> list[tuple[str, str, str, list[Row]]]:
    """The runs the fourth prediction is read on: the start of their macros' names, their status, what they are, and the runs."""
    searched = {tuple(case.split()) for case in c.searched}
    calm = [r for r in rows if r["input"] <= c.long_run]
    return [
        ("", "Primary, the frozen analysis", "all runs", rows),
        ("Late", "Sensitivity check, written before these trials were run", "trials 2 and 3 only", late(rows)),
        ("PostHocWithoutSearched", "Post hoc check", f"without {' and '.join(c.searched)}", [r for r in rows if r["key"] not in searched]),
        ("PostHocWithoutLongRuns", "Post hoc check", f"without the {len(rows) - len(calm)} runs above {c.long_run:,} input tokens", calm),
    ]


def searched_part(c: Comparison, rows: list[Row], contrast: tuple[str, str]) -> tuple[float, float]:
    """Of a contrast's mean difference in input tokens, the part the searched cases make, and the other cases' part."""
    one, other = (case_means(rows, harness, "input") for harness in contrast)
    there = sum(one[key] - other[key] for key in (tuple(case.split()) for case in c.searched)) / len(one)
    return there, effect(rows, contrast, "input")["difference"] - there


def spread(rows: list[Row], measure: str) -> tuple[float, float]:
    """One configuration's standard deviation between its cases' means, and between the trials of a case."""
    by = defaultdict(list)
    for r in rows:
        by[r["key"]].append(r[measure])
    return stdev(map(fmean, by.values())), math.sqrt(fmean(map(variance, by.values())))


def longest(rows: list[Row], harness: str) -> Row:
    return max(of(rows, harness), key=lambda r: r["input"])


# Task 0 --------------------------------------------------------------------------------------------------------------


def task0(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """One table per task: a row per model and harness with the mean of each measurement over its runs and the runs right,
    then every failed run with the verifier's reason or the harness's error, cases of one reason together."""
    parts = []
    for task in config.tasks:
        rows, failures = [], []
        for model in config.models:
            reasons: dict[tuple[str, str], list[str]] = defaultdict(list)
            for harness in config.harnesses:
                made = grouped[task, harness, model]
                s = stats(made)
                rows.append([tex(short(model)), harness, f"{s['cached']:,.0f}", f"{s['input']:,.0f}", f"{s['output']:,.0f}", f"{s['right']}/{s['runs']}", f"{s['seconds']:.1f}"])
                for r in made:
                    if not right(r):
                        reasons[harness, f"{'error: ' if outcome(r) == 'error' else ''}{why(r)}"].append(r["run"]["case"])
            failed = sum(map(len, reasons.values()))
            failures.append(rf"\par\smallskip\noindent\textbf{{Failed runs, {tex(short(model))}: {failed or 'none'}}}\par\nopagebreak")
            failures += [rf"\noindent\hangindent=1.5em\hangafter=1 {harness} {', '.join(cases)}: {tex(reason)}\par" for (harness, reason), cases in reasons.items()]
        parts += [table(task, "llrrrcr", ["Model", "Harness", "Cached", r"Input (incl.\ cached)", "Output", "Right", "Latency (s)"], rows), r"{\footnotesize\raggedright", *failures, "}", ""]
    return "\n".join(parts)


def interrupted(config: ReportConfig) -> list[tuple[tuple[str, str, str, str], dict | None]]:
    """The Task 0 runs a suspension of the computer interrupted, none of which counts: those kept in outputs/superseded/, and
    those report.yaml names, which left no result.json and so have no official result."""
    originals = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((ROOT / "outputs/superseded").glob("*/result.json"))]
    stopped = [(tuple(r["run"][name] for name in ("task", "case", "harness", "model")), r) for r in originals]
    for name in config.unrecorded:
        task, case, harness, model = key = tuple(name.split())
        prefix = benchmark.run_prefix(task, plugins.task_code_hash(task), plugins.benchmark_version(), case, harness, model)
        if (made := sum(not (path / "result.json").exists() for path in (ROOT / "outputs").glob(f"{prefix}--started-at-*"))) != 1:
            raise SystemExit(f"outputs/ has {made} runs of {name} without a result.json: report.yaml names one")
        stopped.append((key, None))
    return stopped


def measured(result: dict) -> dict[str, str]:
    """One run's measurements."""
    efficiency = result["efficiency"]
    return {"Input": f"{efficiency['tokens']['input']:,}", "Output": f"{efficiency['tokens']['output']:,}", "Calls": str(efficiency["model_calls"]), "Seconds": f"{efficiency['seconds']['total']:.1f}", "Cost": show("cost", efficiency["cost_usd"])}


def task0_notes(config: ReportConfig, found: dict[tuple[str, str, str, str], list[dict]], chosen: list[dict]) -> str:
    """The Task 0 runs whose result.json counts other model calls than the proxy's log holds as answered, with the calls the
    two differ on, and the interrupted runs beside the ones that replaced them."""
    differing = []
    for r in chosen:
        calls = [json.loads(line) for line in (r["folder"] / "raw/model/calls.jsonl").read_text(encoding="utf-8").splitlines()]
        status = {call["call"]: call["status"] for call in calls}
        answered = {n for n in status if status[n] == 200}
        counted = {call["model_call"] for call in transcript(r)["model_calls"]}
        if counted != answered:
            run = r["run"]
            odd = [f"call {n} answered, not counted: the run {tex(why(r))}" for n in sorted(answered - counted)] + [f"call {n} refused with {status[n]}, counted" for n in sorted(counted - answered)]
            differing += [f"{run['task']} {run['case']}, {run['harness']}, {tex(short(run['model']))}", [str(r["efficiency"]["model_calls"]), str(len(answered)), "; ".join(odd)]]
    replaced, notes = [], []
    for key, original in interrupted(config):
        replacement, named = found[key][0], f"{key[0]} {key[1]}, {key[2]}, {tex(short(key[3]))}"
        first = ["interrupted, not counted", outcome(original), *measured(original).values()] if original else ["interrupted, no result.json, not scored", *["--"] * 6]
        replaced += [named, first, ["replacement, counted", outcome(replacement), *measured(replacement).values()]]
        if original is None:
            notes.append(f"The interrupted run of {named} left no result.json, so it has no official result and isn't scored. Its replacement is the run that counts, and is {outcome(replacement)}.")
    return "\n".join([
        table("Model calls recorded and answered", "rrl", ["Recorded", "Answered", "Difference"], differing, numbered=True),
        table("Runs made again after a suspension of the computer", "llrrrrr", ["Run", "Outcome", "Input", "Output", "Calls", "Latency (s)", "Cost"], replaced, numbered=True),
        *map(note, notes),
    ])


# The comparison ------------------------------------------------------------------------------------------------------


def effects(rows: list[Row], contrasts: list[tuple[str, str]], measures: dict[str, str]) -> str:
    cells = []
    for measure, name in measures.items():
        cells.append(name)
        for contrast in contrasts:
            e = effect(rows, contrast, measure)
            cells.append([against(contrast), show(measure, e["difference"], True), percent(e["change"]), middle(measure, e["median"], True), f"{e['fewer']} / {e['same']} / {e['more']}"])
    return table("Effect sizes, per run", "lrrrc", ["", "Mean difference", "Change", "Median difference", "Cases fewer/same/more"], cells)


def intervals(c: Comparison, rows: list[Row], measures: dict[str, str]) -> str:
    cells = []
    for measure, name in measures.items():
        cells.append(name)
        for contrast in c.contrasts:
            low, high = span(c, rows, contrast, measure)
            least, most = interval(c, change, matched(rows, contrast, measure))
            cells.append([against(contrast), between(measure, (low, high)), f"{percent(least)} to {percent(most)}", "less" if high < 0 else "more" if low > 0 else "inconclusive"])
    return table(r"95\% intervals, per run", "lccl", ["", "Of the mean difference", "Of the change", "Reading"], cells)


def comparison(config: ReportConfig, rows: list[Row]) -> str:
    c = config.comparison
    total = len(of(rows, c.baseline))

    def share(g: list[Row], harness: str) -> str:
        return f"{sum(r['right'] for r in of(g, harness))}/{len(of(g, harness))}"

    cells = [["Runs right", *[share(rows, h) for h in c.harnesses]]]
    for measure, name in MEASURES.items():
        cells.append([f"{name}, mean", *[show(measure, fmean(r[measure] for r in of(rows, h))) for h in c.harnesses]])
        if measure in PRIMARY:
            cells.append([f"{name}, median", *[middle(measure, median(r[measure] for r in of(rows, h))) for h in c.harnesses]])
    parts = [table("The three configurations, per run", "lrrr", ["", *c.harnesses], cells), effects(rows, c.contrasts, PRIMARY), intervals(c, rows, PRIMARY)]

    cells = []
    for contrast in c.contrasts:
        one, other = ({key: round(value * c.trials) for key, value in case_means(rows, h, "right").items()} for h in contrast)
        lost = [f"{' '.join(key)} ({other[key]} to {one[key]})" for key in one if one[key] < other[key]]
        fewer = sum(other.values()) - sum(one.values())
        cells.append([against(contrast), f"{sum(one.values())}/{total}", f"{sum(other.values())}/{total}", "no" if fewer <= 0 else f"yes, {'within' if fewer <= c.tolerance else 'beyond'} the tolerance", "; ".join(lost) or "none"])
    parts.append(table("Correctness", "lcccl", ["Contrast", "Right", "Against", "Decrease", "Cases that lost a right run"], cells))

    hypothesis = (c.tool, c.baseline)
    columns = []
    for g in (rows, late(rows)):
        kept = sum(r["right"] for r in of(g, c.tool)) >= sum(r["right"] for r in of(g, c.baseline))
        columns.append([verdict(*span(c, g, hypothesis, "calls")), verdict(*span(c, g, hypothesis, "input")), "maintained" if kept else "evidence contradicting the hypothesis", by_files(c, g, "calls")["verdict"], by_files(c, g, "input")["verdict"]])
    names = ["1. Fewer model calls", "2. Fewer input tokens", "3. Correctness maintained", "4. Most with several files: calls", "4. Most with several files: tokens"]
    parts.append(table(f"The hypothesis, prediction by prediction ({against(hypothesis)})", "lll", ["Prediction", "All three trials (primary)", "Trials 2 and 3 only (sensitivity)"], [list(cell) for cell in zip(names, *columns, strict=True)]))

    cells, paired = [], []
    for task in config.tasks:
        g = [r for r in rows if r["task"] == task]
        cells += [task, *[[h, share(g, h), *[form(k, how(r[k] for r in of(g, h))) for k, how, form in (("calls", fmean, show), ("input", fmean, show), ("input", median, middle), ("output", fmean, show), ("cost", fmean, show), ("seconds", fmean, show))]] for h in c.harnesses]]
        paired.append(task)
        for contrast in c.contrasts:
            calls, tokens = effect(g, contrast, "calls"), effect(g, contrast, "input")
            paired.append([
                against(contrast), show("calls", calls["difference"], True), percent(calls["change"]), f"{calls['fewer']}/{calls['same']}/{calls['more']}", percent(effect(late(g), contrast, "calls")["change"]),
                show("input", tokens["difference"], True), percent(tokens["change"]), middle("input", tokens["median"], True), f"{tokens['fewer']}/{tokens['same']}/{tokens['more']}", percent(effect(late(g), contrast, "input")["change"]),
            ])
    parts.append(table("By task, means per run", "lcrrrrrr", ["", "Right", "Calls", "Input", "Input, median", "Output", "Cost", "Latency (s)"], cells))
    parts.append(table("By task, paired differences per run (f/s/m: cases with fewer, the same, more; t2--3: the change in trials 2 and 3 only)", "lrrcr@{\\quad}rrrcr", ["", "Calls", "Change", "f/s/m", "t2--3", "Input", "Change", "Median", "f/s/m", "t2--3"], paired))
    return "\n".join(parts)


def stability(config: ReportConfig, rows: list[Row]) -> str:
    c = config.comparison
    cells, spreads = [], []
    for harness in c.harnesses:
        for trial in range(1, c.trials + 1):
            g = [r for r in of(rows, harness) if r["trial"] == trial]
            cells.append([harness, str(trial), f"{sum(r['right'] for r in g)}/{len(g)}", *[form(k, how(r[k] for r in g)) for k in PRIMARY for how, form in ((fmean, show), (median, middle))]])
        spreads += [[harness, name, *[show(measure, value) for value in spread(of(rows, harness), measure)]] for measure, name in PRIMARY.items()]
    return "\n".join([
        table("Every trial on its own", "lccrrrr", ["Configuration", "Trial", "Right", "Calls, mean", "Calls, median", "Input, mean", "Input, median"], cells),
        table("Spread (standard deviations)", "llrr", ["Configuration", "Per run", "Between cases", "Between trials of a case"], spreads),
    ])


def sensitivity(config: ReportConfig, rows: list[Row]) -> str:
    c = config.comparison
    searched = {tuple(case.split()) for case in c.searched}
    dearest = [longest(rows, h) for h in c.harnesses]
    named = " and ".join(c.searched)
    kept = {
        "All runs (primary)": rows,
        "Without runs that ended in an error": [r for r in rows if not r["error"]],
        "Right runs only": [r for r in rows if r["right"]],
        "Trials 2 and 3 only": late(rows),
        f"Without {named}": [r for r in rows if r["key"] not in searched],
        "Without each configuration's largest run by input tokens": [r for r in rows if all(r is not d for d in dearest)],
        f"{c.tool} only where its first call used the tool (those runs chose themselves)": [r for r in rows if r["harness"] != c.tool or r["first"]],
    }
    cells = []
    for name, g in kept.items():
        if g == rows and name != "All runs (primary)":
            cells.append(f"{name}: the same {len(g)} runs, so as above")
            continue
        cells.append(f"{name}: {len(g)} runs")
        for contrast in c.contrasts:
            calls, tokens = effect(g, contrast, "calls"), effect(g, contrast, "input")
            cells.append([against(contrast), show("calls", calls["difference"], True), between("calls", span(c, g, contrast, "calls")), show("input", tokens["difference"], True), between("input", span(c, g, contrast, "input")), middle("input", tokens["median"], True)])
    parts = [table("Planned sensitivity analyses", "lrcrcr", ["", "Calls", r"95\% interval", "Input", r"95\% interval", "Median"], cells)]

    cells = []
    for _, status, name, g in selections(c, rows):
        many, one = by_files(c, g, "calls")["cases"]
        cells += [f"{status}: {name}", ["Cases", str(many), str(one), "", "", ""]]
        for measure, label in PRIMARY.items():
            found = by_files(c, g, measure)
            cells.append([label, *[show(measure, found[k], True) for k in ("many", "one", "gap")], between(measure, found["span"]), found["verdict"]])
            if g is rows:
                cells.append([r"\quad in percent", *map(percent, found["shares"]), "", "", "descriptive"])
    parts.append(table(f"Prediction 4: saved per run by {c.tool} against {c.baseline}, by the number of starting files", "lrrrcl", ["", "Several files", "One file", "Gap", r"95\% interval", "Reading"], cells))
    parts.append(note(f"In percent: of the group's model calls or input tokens with {c.baseline}, from the case means. The readings rest on the gap between the savings per run and its interval."))

    cells = [[r["harness"], " ".join(r["key"]), str(r["trial"]), show("input", r["input"]), show("calls", r["calls"]).removesuffix(".00"), "right" if r["right"] else "not right"] for r in sorted(rows, key=lambda r: -r["input"]) if r["input"] > c.long_run]
    parts.append(table(f"Post hoc: the runs above {c.long_run:,} input tokens", "llcrrl", ["Configuration", "Case", "Trial", "Input", "Calls", "Outcome"], cells))
    cells = []
    for contrast in c.contrasts:
        parted = searched_part(c, rows, contrast)
        cells.append([against(contrast), show("input", sum(parted), True), *[f"{show('input', part, True)} ({part / sum(parted):.0%})".replace("%", r"\%") for part in parted]])
    parts.append(table(f"Post hoc: the part of {named} in the mean difference in input tokens", "lrrr", ["Contrast", "Mean difference", "From these cases", "From the others"], cells))
    cells = []
    for measure in ("calls", "input", "cost", "seconds"):
        cells.append(MEASURES[measure])
        for contrast in c.contrasts:
            cells.append([against(contrast)])
            for g in (rows, late(rows)):
                typical, low, high = typical_case(c, g, contrast, measure)
                cells[-1] += [percent(typical), f"{percent(low)} to {percent(high)}"]
    parts.append(table("Post hoc: the typical case, the geometric mean of the cases' ratios", "lrcrc", ["", "All trials", r"95\% interval", "Trials 2 and 3", r"95\% interval"], cells))
    return "\n".join(parts)


def typical_case(c: Comparison, rows: list[Row], contrast: tuple[str, str], measure: str) -> tuple[float, float, float]:
    """The change of the typical case: every case weighs alike, however large its runs."""
    ratios = [math.log(one / other) for one, other in matched(rows, contrast, measure)]
    low, high = interval(c, fmean, ratios)
    return math.exp(fmean(ratios)) - 1, math.exp(low) - 1, math.exp(high) - 1


# Numbers and figures -------------------------------------------------------------------------------------------------


def numbers(config: ReportConfig, found: dict[tuple[str, str, str, str], list[dict]], grouped: dict[tuple[str, str, str], list[dict]], rows: list[Row]) -> str:
    """Task 0's macros as in the template, for each harness and model over all the tasks, e.g.
    \\CodexDeepseekVFourOneFlashOneZeroOneSevenAccuracy, and \\TotalRuns and \\TotalCost of its runs; then for each model
    alone and with each task. The comparison's start with Comparison, e.g. \\ComparisonPiBriefingInput, its contrasts' with
    the two configurations, e.g. \\PiBriefingVsPiCallsDifference, with Late before them for trials 2 and 3 only, and a
    task's with the task before them. README.md says where each comes from."""
    values: dict[str, str] = {}

    def put(prefix: tuple[str, ...], named: dict[str, object]) -> None:
        for key, value in named.items():
            if (name := macro(*prefix, key)) in values:
                raise ValueError(f"two numbers are named \\{name}")
            values[name] = str(value)

    def summed(prefix: tuple[str, ...], results: list[dict]) -> None:
        s = stats(results)
        put(prefix, {"Runs": s["runs"], "Right": s["right"], "Accuracy": f"{100 * s['right'] / s['runs']:.1f}".removesuffix(".0"), "Input": f"{s['input']:,.0f}", "InputMedian": middle("input", s["median"]), "Cached": f"{s['cached']:,.0f}", "Output": f"{s['output']:,.0f}", "Seconds": f"{s['seconds']:.1f}", "Calls": f"{s['calls']:.1f}", "Cost": f"{s['cost']:.2f}", **failures(results)})

    for model in config.models:
        for harness in config.harnesses:
            summed((harness, short(model)), [r for task in config.tasks for r in grouped[task, harness, model]])
        of_model = [r for task in config.tasks for harness in config.harnesses for r in grouped[task, harness, model]]
        summed((short(model),), of_model)
        put((short(model),), {"Wrong": sum(outcome(r) == "wrong" for r in of_model)})
        for task in config.tasks:
            of_task = [r for harness in config.harnesses for r in grouped[task, harness, model]]
            put((task, short(model)), {"Right": sum(map(right, of_task)), "Runs": len(of_task), **failures(of_task)})
            for harness in config.harnesses:
                summed((task, harness, short(model)), grouped[task, harness, model])
        asked = [r for task in config.tasks for r in grouped[task, "hermes", model] if unknown_tool(r)]
        put(("hermes", short(model)), {"UnknownToolRuns": len(asked), "UnknownToolRight": sum(map(right, asked))})

    c = config.comparison
    every = [r for made in grouped.values() for r in made]
    shared = [r for r in every if r["run"]["harness"] in c.harnesses and r["run"]["model"] == c.model]
    cost, compared = sum(r["efficiency"]["cost_usd"] for r in every), sum(r["cost"] for r in rows)
    put(("Total",), failures(every))
    stopped = interrupted(config)
    put(("Interrupted",), {"Runs": len(stopped), "WithoutResult": sum(original is None for _, original in stopped)})
    for key, original in stopped:
        if original:
            put(("Interrupted", key[2]), measured(original))
        put(("Replacement", key[2]), measured(found[key][0]))
    put((), {"TotalRuns": len(every), "TotalCost": f"{cost:.2f}", "ComparisonRuns": len(rows), "ComparisonCost": f"{compared:.2f}", "SharedRuns": len(shared), "UniqueRuns": len(every) + len(rows) - len(shared), "UniqueCost": f"{cost + compared - sum(r['efficiency']['cost_usd'] for r in shared):.2f}", "Trials": c.trials, "Resamples": f"{c.resamples:,}"})

    for scope, g in {"": rows, **{task: [r for r in rows if r["task"] == task] for task in config.tasks}}.items():
        for harness in c.harnesses:
            mine = of(g, harness)
            put(("Comparison", scope, harness), {"Runs": len(mine), "Right": sum(r["right"] for r in mine), **{macro(k): show(k, fmean(r[k] for r in mine)) for k in MEASURES}, **{f"{macro(k)}Median": middle(k, median(r[k] for r in mine)) for k in PRIMARY}})
        for when, h in (("", g), ("Late", late(g))):
            for contrast in c.contrasts:
                for k in PRIMARY if scope else MEASURES:
                    e = effect(h, contrast, k)
                    name = (when, scope, contrast[0], "vs", contrast[1], k)
                    put(name, {"Difference": show(k, e["difference"], True), "Change": percent(e["change"])})
                    if k in PRIMARY:
                        put(name, {"Median": middle(k, e["median"], True), "Fewer": e["fewer"], "Same": e["same"], "More": e["more"]})
                    if not scope:
                        low, high = span(c, h, contrast, k)
                        put(name, {"Low": show(k, low, True), "High": show(k, high, True)})
    for when, _, _, g in selections(c, rows):
        for k in PRIMARY:
            saved = by_files(c, g, k)
            put((when, "SeveralFiles", k), {"Saved": show(k, saved["many"], True), "Gap": show(k, saved["gap"], True), "Low": show(k, saved["span"][0], True), "High": show(k, saved["span"][1], True)})
            put((when, "OneFile", k), {"Saved": show(k, saved["one"], True)})
            if g is rows:
                for group, share in zip(("SeveralFiles", "OneFile"), saved["shares"], strict=True):
                    put((group, k), {"SavedPercent": percent(share)})
        put((when,), dict(zip(("SeveralFilesCases", "OneFileCases"), saved["cases"], strict=True)))
    for when, g in (("", rows), ("Late", late(rows))):
        for contrast in c.contrasts:
            for k in PRIMARY:
                typical, low, high = typical_case(c, g, contrast, k)
                put((when, "Typical", contrast[0], "vs", contrast[1], k), {"Change": percent(typical), "Low": percent(low), "High": percent(high)})
    for contrast in c.contrasts:
        parted = searched_part(c, rows, contrast)
        for whose, part in zip(("Searched", "Others"), parted, strict=True):
            put(("PostHoc", contrast[0], "vs", contrast[1], "InputFrom", whose), {"": show("input", part, True), "Share": f"{part / sum(parted):.0%}".replace("%", r"\%")})
    long = [r for r in rows if r["input"] > c.long_run]
    for r in long:
        put(("PostHocLongRun", r["harness"], *r["key"]), {"Trial": r["trial"], "Input": show("input", r["input"]), "Calls": r["calls"]})
    put((), {"LongRuns": len(long), "ToolInFirstCall": sum(r["first"] for r in rows)})
    for harness in c.harnesses:
        for trial in range(1, c.trials + 1):
            mine = [r for r in of(rows, harness) if r["trial"] == trial]
            put(("Trial", str(trial), harness), {"Runs": len(mine), "Right": sum(r["right"] for r in mine)})
            for k in PRIMARY:
                put(("Trial", str(trial), harness, k), {"": show(k, fmean(r[k] for r in mine)), "Median": middle(k, median(r[k] for r in mine))})
        for k in PRIMARY:
            put(("Spread", harness, k), dict(zip(("BetweenCases", "BetweenTrials"), (show(k, value) for value in spread(of(rows, harness), k)), strict=True)))
    return macros(values)


def macros(values: dict[str, str]) -> str:
    return "".join(f"\\newcommand{{\\{name}}}{{{value}}}\n" for name, value in values.items())


def exploratory(config: ReportConfig, grouped: dict[tuple[str, str, str], list[dict]]) -> str:
    """Why runs failed, by the exploratory analysis of Task 0 kept in failure_analysis.csv: one category per failed run, and of
    all runs whether the skill was opened. It only describes the official outcomes, and the script fails if it differs
    from one. SolutionAccepted counts the failed runs whose stated solution the verifier accepts once it is put into the
    required form; those runs stay failures."""
    with open(HERE / "failure_analysis.csv", encoding="utf-8", newline="") as file:
        analysed = {(r["task"], r["case"], r["harness"], r["model"]): r for r in csv.DictReader(file)}
    official = {(task, r["run"]["case"], harness, model): outcome(r) for (task, harness, model), made in grouped.items() for r in made}
    if {key: r["outcome"] for key, r in analysed.items()} != official or any((r["outcome"] == "right") != (r["category"] == "") for r in analysed.values()):
        raise SystemExit("failure_analysis.csv doesn't hold the official outcome of every Task 0 run")
    categories = sorted({r["category"] for r in analysed.values()} - {""})
    values = {}
    for model in config.models:
        for scope in ("", *config.harnesses, *config.tasks):
            mine = [r for (task, _, harness, of_model), r in analysed.items() if of_model == model and scope in ("", task, harness)]
            opened, accepted = [r for r in mine if r["skill_opened"] == "1"], [r for r in mine if r["category"] and r["solution"] == "right"]
            counts = {category: sum(r["category"] == category for r in mine) for category in categories} | {"SkillOpened": len(opened), "SkillOpenedRight": sum(r["outcome"] == "right" for r in opened), "SolutionAccepted": len(accepted), "SolutionAcceptedSkillNotOpened": sum(r not in opened for r in accepted)}
            values |= {macro("Exploratory", scope, short(model), name): str(count) for name, count in counts.items()}
    return "% Exploratory: why Task 0 runs failed. The official outcomes are in numbers.tex, and nothing here changes one.\n" + macros(values)


COLORS = ["#257de0", "#f47230", "#00b894"]
MARKERS = ["o", "s", "D"]
INK, QUIET, GRID = "#191919", "#666666", "#dddddd"


def axes(fig_axes: list) -> None:
    for ax in fig_axes:
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(GRID)
        ax.tick_params(length=0, labelsize=8, labelcolor=INK)
        ax.set_axisbelow(True)


def save(fig: plt.Figure, name: str) -> None:
    fig.savefig(HERE / name, metadata={"CreationDate": None})  # the same runs give the same bytes
    plt.close(fig)


def main_plot(config: ReportConfig, rows: list[Row]) -> None:
    """The comparison by task: the share of runs right, the mean model calls per run, and the mean and median input tokens."""
    c = config.comparison
    fig, (top, middle, bottom) = plt.subplots(3, 1, figsize=(6.5, 6), sharex=True, height_ratios=[1, 2, 2.4])
    width = 0.24
    for i, harness in enumerate(c.harnesses):
        g = [[r for r in of(rows, harness) if r["task"] == task] for task in config.tasks]
        xs = [t + (i - 1) * (width + 0.02) for t in range(len(config.tasks))]
        top.bar(xs, [100 * fmean(r["right"] for r in made) for made in g], width, color=COLORS[i], label=harness)
        bars = middle.bar(xs, [fmean(r["calls"] for r in made) for made in g], width, color=COLORS[i])
        middle.bar_label(bars, fmt="%.1f", fontsize=7, color=INK, padding=1)
        means, medians = [fmean(r["input"] for r in made) for made in g], [median(r["input"] for r in made) for made in g]
        bottom.vlines(xs, medians, means, color=COLORS[i], linewidth=1.5)
        bottom.scatter(xs, means, s=36, marker=MARKERS[i], color=COLORS[i], zorder=3)
        bottom.scatter(xs, medians, s=110, marker="_", color=INK, linewidth=1.5, zorder=4)
    top.set_ylabel("Runs right (%)", fontsize=8)
    top.set_yticks([0, 50, 100])
    middle.set_ylabel("Model calls per run, mean", fontsize=8)
    middle.set_yticks([0, 2, 4, 6, 8])
    bottom.set_ylabel("Input tokens per run (log scale)\ncolored mark: mean, dash: median", fontsize=8)
    bottom.set_yscale("log")
    bottom.set_yticks([5000, 10000, 20000, 50000, 100000], ["5K", "10K", "20K", "50K", "100K"])
    bottom.minorticks_off()
    bottom.set_xticks(range(len(config.tasks)), [task.replace("-", "-\n", 1) for task in config.tasks])
    axes([top, middle, bottom])
    for ax in (top, middle, bottom):
        ax.grid(axis="y", color=GRID, linewidth=0.6)
    fig.legend(*top.get_legend_handles_labels(), loc="upper center", ncol=3, fontsize=8, frameon=False)
    fig.align_ylabels()
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    save(fig, "main_plot.pdf")


def paired_plot(config: ReportConfig, rows: list[Row]) -> None:
    """Every contrast's mean paired difference with its 95% interval, from all the trials and from trials 2 and 3 only, and the
    median case's difference."""
    c = config.comparison
    fig, panels = plt.subplots(1, 2, figsize=(6.5, 3.1), sharey=True)
    for ax, (measure, name) in zip(panels, PRIMARY.items(), strict=True):
        ax.axvline(0, color=QUIET, linewidth=1)
        for g, offset, color, face, label in ((rows, -0.14, COLORS[0], COLORS[0], "all three trials (primary)"), (late(rows), 0.14, QUIET, "white", "trials 2 and 3 only (sensitivity)")):
            ys = [y + offset for y in range(len(c.contrasts))]
            spans = [span(c, g, contrast, measure) for contrast in c.contrasts]
            found = [effect(g, contrast, measure) for contrast in c.contrasts]
            ax.hlines(ys, [low for low, _ in spans], [high for _, high in spans], color=color, linewidth=2)
            ax.scatter([e["difference"] for e in found], ys, s=36, color=color, facecolor=face, linewidth=1.5, zorder=3, label=f"mean and 95% interval, {label}")
            ax.scatter([e["median"] for e in found], ys, s=60, marker="|", color=INK, linewidth=1.5, zorder=4, label="median case" if face == "white" else None)
        ax.set_xlabel(f"{name} per run, difference\n(negative: the first configuration uses fewer)", fontsize=8)
        ax.grid(axis="x", color=GRID, linewidth=0.6)
    panels[0].set_yticks(range(len(c.contrasts)), [f"{one}\n− {other}" for one, other in c.contrasts])
    panels[0].set_ylim(len(c.contrasts) - 0.5, -0.5)
    panels[1].xaxis.set_major_formatter(lambda x, _: f"{x / 1000:+.0f}K".replace("-", "−") if x else "0")
    axes(list(panels))
    fig.legend(*panels[0].get_legend_handles_labels(), loc="upper center", ncol=2, fontsize=7, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    save(fig, "paired_plot.pdf")


def main(config: ReportConfig) -> None:
    found = runs(config)
    grouped = {(task, harness, model): [found[task, case.id, harness, model][0] for case in plugins.use_cases(task)] for task in config.tasks for harness in config.harnesses for model in config.models}
    rows = trials(config, found)
    c = config.comparison
    written = {
        "numbers.tex": numbers(config, found, grouped, rows),
        "failure_numbers.tex": exploratory(config, grouped),
        "task0.tex": task0(config, grouped),
        "task0_notes.tex": task0_notes(config, found, [r for made in grouped.values() for r in made]),
        "comparison.tex": comparison(config, rows),
        "secondary.tex": effects(rows, c.contrasts, SECONDARY) + "\n" + intervals(c, rows, SECONDARY),
        "stability.tex": stability(config, rows),
        "sensitivity.tex": sensitivity(config, rows),
    }
    for name, text in written.items():
        (HERE / name).write_text(text, encoding="utf-8")
    main_plot(config, rows)
    paired_plot(config, rows)
    print(f"wrote {', '.join(written)}, main_plot.pdf and paired_plot.pdf in {HERE}: {sum(map(len, grouped.values()))} Task 0 runs, {len(rows)} comparison runs")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
