"""The repeat analysis of report sections 7 and 8: every tool call of the base harness's and the cache variant's runs,
sorted into the abstract's four buckets, and the cache's own audit.

    uv run --with matplotlib reports/pp63/make_numbers.py    (writes these too)

Each run's calls come from its transcript.json, the benchmark's normalized view of what every harness did. Within a run,
a tool call is
  * first: no earlier call of the same tool has the same key or a near one;
  * an exact repeat: an earlier call of the same tool had the same arguments;
  * a normalized repeat: the same arguments once normalized as harnesses/pi-toolcache/toolcache_server.py normalizes
    them (its own functions: a read's resolved path and default span, a command's unquoted spacing);
  * near: an earlier call of the same tool is within NEAR_BITS bits of SimHash (the server's own simhash).
An exact or normalized repeat is reducible when a cache would have been right to answer it: its output equals the
earlier call's, and it is neither a write or edit nor a command that may write (a redirection to a file, tee, rm, mv, cp,
mkdir, touch, sed -i, an install); any other repeat is legitimate. A cache-variant call answered "[cached]" is a served
reducible repeat. The abstract's metric is reducible repeats executed (not served) per run, base against variant.

The variant's server log (workspace/.toolcache_log.jsonl, written when the run ends) gives the audit of every cached
answer: the call run again and its output compared, so a difference is a false serve. Near repeats are never served;
for every near pair in either harness's runs, whether the two outputs differ says how often serving near repeats within
a given number of bits would have been wrong.

Runs of the variant's earlier versions (make_numbers.runs keeps them apart) are only counted, with the calls they
answered from the cache.

It writes, beside it, repeats.tex (a macro for every number and two tables) and repeats_plot.pdf.
"""

import importlib.util
import json
import os
import re
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIGITS = "Zero One Two Three Four Five Six Seven Eight Nine".split()
CACHED = re.compile(r"\[cached\] Unchanged: same result as toolcache call (\d+) above\.")
# A command that may write a file: a redirection to anything but /dev/null, or a command that writes by nature.
WRITES = re.compile(r"(?<![-=<>&\d])>>?\s*(?!/dev/null)[\w./~\"'$]|\b(tee|rm|mv|cp|mkdir|touch|chmod|ln|git)\b|\bsed\s+-i|\b(pip3?|npm|uv)\s+(install|add|sync)\b|write_text\(|open\([^)]*['\"][wax]")
WORKSPACE = re.compile(r"Current working directory: (\S+)")
THRESHOLDS = [0, 4, 8, 12, 16, 20]
# The tools counted by name in repeats.tex (\\RepBaseToolBash, \\RepCacheToolMcpToolcacheRead): pi's own and the cache's.
TOOLS = ["read", "bash", "write", "edit", "mcp__toolcache__read", "mcp__toolcache__run"]
# The buckets' colors in the figure: the first three slots of the categorical palette make_numbers.py uses, which
# pass the colorblind and normal-vision separation checks pairwise on white; the bucket table carries the values.
BUCKET_COLORS = {"first": "#257de0", "near": "#f47230", "repeat": "#00b894"}


def _server():
    """harnesses/pi-toolcache/toolcache_server.py as a module, for its normalization and SimHash."""
    spec = importlib.util.spec_from_file_location("toolcache_server", ROOT / "harnesses" / "pi-toolcache" / "toolcache_server.py")
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True  # no __pycache__ in the harness's folder
    spec.loader.exec_module(module)
    return module


SERVER = _server()


# Each reference harness's tools that read a file, run a command or write a file (claude's Read and Bash, codex's
# exec_command, hermes's read_file, terminal and execute_code, dsh's and pi's read and bash), and the cache's.
KINDS = {
    "read": "read", "read_file": "read",
    "run": "run", "bash": "run", "exec_command": "run", "terminal": "run", "execute_code": "run",
    "write": "write", "edit": "write", "write_file": "write",
}


def kind(name: str) -> str:
    """read, run, write or other, for a harness's own tool or the cache's."""
    base = name.rsplit("__", 1)[-1] if name.startswith("mcp__") else name
    return KINDS.get(base.lower(), "other")


def path_of(arguments: dict) -> str | None:
    """A read's file, as each harness names the argument."""
    found = arguments.get("path", arguments.get("file_path"))
    return None if found is None else str(found)


def command_of(arguments: dict) -> str | None:
    """A run's command or code, as each harness names the argument."""
    found = arguments.get("command", arguments.get("cmd", arguments.get("code")))
    return None if found is None else str(found)


def calls_of(folder: Path) -> tuple[list[dict], str | None]:
    """The run's tool calls in the order the model made them, each {name, arguments, output}, and its workspace path.

    A call's result is found by its tool_call_id wherever the transcript holds it, since some harnesses log a result
    before the call it answers. A call with no result has output None."""
    entries = json.loads((folder / "transcript.json").read_text(encoding="utf-8"))["entries"]
    results = {
        entry["tool_call_id"]: entry["content"] if isinstance(entry["content"], str) else json.dumps(entry["content"], sort_keys=True)
        for entry in entries
        if entry["type"] == "tool_result" and entry.get("tool_call_id") is not None
    }
    workspace = None
    calls: dict[str, dict] = {}
    for entry in entries:
        if workspace is None and entry["type"].startswith("system_prompt") and isinstance(entry["content"], str):
            if found := WORKSPACE.search(entry["content"]):
                workspace = found.group(1)
        if entry["type"] == "assistant_tool_call":
            arguments = entry["content"].get("arguments")
            if isinstance(arguments, str):
                try:
                    arguments = json.loads(arguments)
                except json.JSONDecodeError:
                    arguments = {"text": arguments}
            call_id = entry["tool_call_id"]
            calls[call_id] = {
                "name": entry["content"]["name"],
                "arguments": arguments if isinstance(arguments, dict) else {"value": arguments},
                "output": results.get(call_id),
                "model_call": entry.get("model_call"),
            }
    return list(calls.values()), workspace


def keys(name: str, arguments: dict, workspace: str | None) -> tuple[str, str, str]:
    """The call's exact key, its normalized key and the text its SimHash is taken over, as the server takes them."""
    exact = json.dumps([name, {k: v for k, v in arguments.items() if k != "fresh"}], sort_keys=True)
    what = kind(name)
    if what == "read" and path_of(arguments) is not None:
        path = os.path.normpath(os.path.join(workspace or "", path_of(arguments)))
        start, count = SERVER.read_span(arguments)
        shown = os.path.relpath(path, workspace) if workspace and path.startswith(workspace) else path
        return exact, json.dumps([name, path, start, count]), f"read {shown} {start} {count}"
    if what == "run" and command_of(arguments) is not None:
        normal = SERVER.normal_command(command_of(arguments))
        return exact, json.dumps([name, normal]), f"run {normal}"
    text = json.dumps(arguments, sort_keys=True)
    return exact, json.dumps([name, text]), f"{name} {text}"


def classify(calls: list[dict], workspace: str | None) -> list[dict]:
    """Each call's bucket; for a repeat whether it is reducible, for a near call its bits and whether its output differs."""
    seen: list[dict] = []
    rows = []
    for call in calls:
        exact, key, text = keys(call["name"], call["arguments"], workspace)
        known = call["output"] is not None
        output = call["output"] or ""
        served = kind(call["name"]) in ("read", "run") and call["name"].startswith("mcp__") and CACHED.fullmatch(output.strip()) is not None
        value = SERVER.simhash(text)
        row = {"tool": call["name"], "native": not call["name"].startswith("mcp__"), "served": served, "chars": len(output), "model_call": call.get("model_call")}
        same_key = [other for other in seen if other["key"] == key]
        if same_key:
            earlier = same_key[-1]
            writer = kind(call["name"]) == "write" or (kind(call["name"]) == "run" and WRITES.search(command_of(call["arguments"]) or "") is not None)
            row.update(
                bucket="exact" if any(other["exact"] == exact for other in same_key) else "normalized",
                reducible=served or (known and earlier["known"] and output == earlier["output"] and not writer),
                repeated_chars=len(earlier["output"]),
            )
            effective, effective_known = (earlier["output"], earlier["known"]) if served else (output, known)
        else:
            near = min(((bin(other["simhash"] ^ value).count("1"), -i) for i, other in enumerate(seen) if other["name"] == call["name"]), default=None)
            if near is not None and near[0] <= SERVER.NEAR_BITS:
                other = seen[-near[1]]
                # A pair with an output the transcript does not hold is left out of the shares (differs None).
                row.update(bucket="near", bits=near[0], differs=output != other["output"] if known and other["known"] else None)
            else:
                row["bucket"] = "first"
            effective, effective_known = output, known
        seen.append({"name": call["name"], "key": key, "exact": exact, "simhash": value, "output": effective, "known": effective_known})
        rows.append(row)
    return rows


def summary(rows: list[dict]) -> dict:
    """A run's counts of calls by bucket, of repeats by kind, and of calls by tool name (tools)."""
    repeats = [r for r in rows if r["bucket"] in ("exact", "normalized")]
    executed = [r for r in repeats if r["reducible"] and not r["served"]]
    return {
        "calls": len(rows),
        "native": sum(r["native"] for r in rows),
        "first": sum(r["bucket"] == "first" for r in rows),
        "exact": sum(r["bucket"] == "exact" for r in rows),
        "normalized": sum(r["bucket"] == "normalized" for r in rows),
        "near": sum(r["bucket"] == "near" for r in rows),
        "reducible": sum(r["reducible"] for r in repeats),
        "legitimate": sum(not r["reducible"] for r in repeats),
        "served": sum(r["served"] for r in rows),
        "executed": len(executed),
        "executed_chars": sum(r["chars"] for r in executed),
        "served_chars": sum(r["repeated_chars"] for r in repeats if r["served"]),
        "tools": {tool: sum(r["tool"] == tool for r in rows) for tool in {r["tool"] for r in rows}},
    }


def log_of(folder: Path) -> list[dict] | None:
    path = folder / "workspace" / ".toolcache_log.jsonl"
    if not path.is_file():
        return None
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def macro(*parts: str) -> str:
    words = re.split(r"[^A-Za-z]+", re.sub(r"\d", lambda d: f" {DIGITS[int(d.group())]} ", " ".join(parts)))
    return "".join(word[:1].upper() + word[1:] for word in words)


def tex(text: str) -> str:
    return re.sub(r"([&%$#_{}])", r"\\\1", text)


def percent(part: float, whole: float) -> str:
    return f"{100 * part / whole:.0f}" if whole else "--"


def analyse(tasks: list[str], model: str, base: str, variant: str, grouped: dict) -> dict:
    """Per task and harness the per-run summaries and its near calls' bits and whether each one's output differs from the
    earlier call's; every near call's of both harnesses; the variant's audits."""
    per: dict[tuple[str, str], list[dict]] = {}
    near_by: dict[tuple[str, str], list[tuple[int, bool]]] = {}
    near: list[tuple[int, bool | None]] = []
    audits = {"same": 0, "differs": 0, "skipped": 0, "missing": 0}
    logs = 0
    for task in tasks:
        for harness in (base, variant):
            per[task, harness], near_by[task, harness] = [], []
            for result in grouped[task, harness, model]:
                folder = Path(result["_folder"])
                rows = classify(*calls_of(folder))
                per[task, harness].append(summary(rows))
                near_by[task, harness] += [(r["bits"], r["differs"]) for r in rows if r["bucket"] == "near"]
                if harness == variant and (records := log_of(folder)) is not None:
                    logs += 1
                    for record in records:
                        if record.get("served"):
                            audits[record.get("audit", "missing")] = audits.get(record.get("audit", "missing"), 0) + 1
            near += near_by[task, harness]
    return {"per": per, "near": near, "near_by": near_by, "audits": audits, "logs": logs}


def differ_share(pairs: list[tuple[int, bool | None]]) -> str:
    """The percent of near pairs whose two outputs differ, over the pairs whose outputs the transcripts both hold."""
    known = [d for _, d in pairs if d is not None]
    return percent(sum(known), len(known))


def mean_of(summaries: list[dict], key: str) -> float:
    return mean(s[key] for s in summaries) if summaries else 0.0


def totals(runs: list[dict], near: list[tuple[int, bool | None]]) -> dict[str, str]:
    """Counts over the runs: calls, repeats (exact or normalized), legitimate and reducible ones, answers from the cache,
    near calls and the share of them whose output differs from the earlier call's."""
    return {
        "CallsTotal": f"{sum(s['calls'] for s in runs):,}",
        "RepeatsTotal": str(sum(s["exact"] + s["normalized"] for s in runs)),
        "LegitimateTotal": str(sum(s["legitimate"] for s in runs)),
        "ReducibleTotal": str(sum(s["reducible"] for s in runs)),
        "ServedTotal": str(sum(s["served"] for s in runs)),
        "NearTotal": str(len(near)),
        "NearDiffer": differ_share(near),
    }


def write(tasks: list[str], model: str, base: str, variant: str, grouped: dict, older: list[dict] = ()) -> None:
    """repeats.tex: for the base (\\RepBase...) and the variant (\\RepCache...) over all tasks the per-run means and the
    totals, the calls by tool name (\\RepCacheToolWrite) and the runs that called no cache tool, and per task the same
    means and totals (e.g. \\RepCacheMeetingSlotFinderNear); the audit, the near pairs and the earlier versions; the
    bucket table and the near-repeat table. Then repeats_plot.pdf."""
    found = analyse(tasks, model, base, variant, grouped)
    per, near, audits = found["per"], found["near"], found["audits"]
    every = {harness: [s for task in tasks for s in per[task, harness]] for harness in (base, variant)}
    lines = []
    for harness, name in ((base, "Base"), (variant, "Cache")):
        for task in tasks:
            runs = per[task, harness]
            values = {
                "Calls": f"{mean_of(runs, 'calls'):.1f}",
                "Near": f"{mean_of(runs, 'near'):.2f}",
                "NativeShare": percent(sum(s["native"] for s in runs), sum(s["calls"] for s in runs)),
                **totals(runs, found["near_by"][task, harness]),
            }
            lines += [f"\\newcommand{{\\{macro('Rep', name, task, key)}}}{{{value}}}" for key, value in values.items()]
        lines += [f"\\newcommand{{\\{macro('Rep', name, key)}}}{{{value}}}" for key, value in totals(every[harness], [n for task in tasks for n in found["near_by"][task, harness]]).items()]
        used = {tool: sum(s["tools"].get(tool, 0) for s in every[harness]) for tool in {t for s in every[harness] for t in s["tools"]}}
        lines += [f"\\newcommand{{\\{macro('Rep', name, 'Tool', tool)}}}{{{used.get(tool, 0)}}}" for tool in TOOLS]
        lines += [
            f"\\newcommand{{\\{macro('Rep', name, 'Tool', 'Other')}}}{{{sum(n for tool, n in used.items() if tool not in TOOLS)}}}",
            f"\\newcommand{{\\{macro('Rep', name, 'RunsWithoutCacheTools')}}}{{{sum(not any(tool.startswith('mcp__') for tool in s['tools']) for s in every[harness])}}}",
        ]
        runs = every[harness]
        values = {
            "Runs": len(runs),
            "Calls": f"{mean_of(runs, 'calls'):.1f}",
            "Repeats": f"{mean_of(runs, 'exact') + mean_of(runs, 'normalized'):.2f}",
            "Exact": f"{mean_of(runs, 'exact'):.2f}",
            "Normalized": f"{mean_of(runs, 'normalized'):.2f}",
            "Near": f"{mean_of(runs, 'near'):.2f}",
            "Reducible": f"{mean_of(runs, 'reducible'):.2f}",
            "Legitimate": f"{mean_of(runs, 'legitimate'):.2f}",
            "Executed": f"{mean_of(runs, 'executed'):.2f}",
            "Served": f"{mean_of(runs, 'served'):.2f}",
            "ExecutedChars": f"{mean_of(runs, 'executed_chars'):,.0f}",
            "NativeShare": percent(sum(s["native"] for s in runs), sum(s["calls"] for s in runs)),
            "HitRate": percent(sum(s["served"] for s in runs), sum(s["calls"] - s["native"] for s in runs)),
        }
        lines += [f"\\newcommand{{\\{macro('Rep', name, key)}}}{{{value}}}" for key, value in values.items()]
    base_executed, cache_executed = mean_of(every[base], "executed"), mean_of(every[variant], "executed")
    audited = audits["same"] + audits["differs"]
    lines += [
        f"\\newcommand{{\\RepExecutedDrop}}{{{percent(base_executed - cache_executed, base_executed)}}}",
        f"\\newcommand{{\\RepServedChars}}{{{mean_of(every[variant], 'served_chars'):,.0f}}}",
        f"\\newcommand{{\\RepLogs}}{{{found['logs']}}}",
        f"\\newcommand{{\\RepAudited}}{{{audited}}}",
        f"\\newcommand{{\\RepAuditSame}}{{{audits['same']}}}",
        f"\\newcommand{{\\RepAuditDiffers}}{{{audits['differs']}}}",
        f"\\newcommand{{\\RepAuditSkipped}}{{{audits['skipped'] + audits['missing']}}}",
        f"\\newcommand{{\\RepFalseServeRate}}{{{percent(audits['differs'], audited)}}}",
        f"\\newcommand{{\\RepNearPairs}}{{{len(near)}}}",
        f"\\newcommand{{\\RepNearDiffer}}{{{differ_share(near)}}}",
    ]
    lines += older_versions([r for r in older if r["run"]["harness"] == variant and r["run"]["model"] == model])
    rows = []
    for task in tasks:
        for harness in (base, variant):
            runs = per[task, harness]
            rows.append(
                f"{tex(task) if harness == base else ''} & \\texttt{{{tex(harness)}}} & {mean_of(runs, 'calls'):.1f} & {mean_of(runs, 'exact'):.2f} & "
                f"{mean_of(runs, 'normalized'):.2f} & {mean_of(runs, 'near'):.2f} & {mean_of(runs, 'legitimate'):.2f} & "
                f"{mean_of(runs, 'executed'):.2f} & {mean_of(runs, 'served'):.2f} \\\\"
            )
    buckets = [
        "\\begin{center}\\footnotesize\\setlength{\\tabcolsep}{4pt}",
        "\\begin{tabular}{llrrrrrrr}\\toprule",
        " & & & \\multicolumn{3}{c}{Repeats and near repeats} & & \\multicolumn{2}{c}{Reducible repeats} \\\\\\cmidrule(lr){4-6}\\cmidrule(lr){8-9}",
        "Task & Harness & Calls & Exact & Normalized & Near & Legitimate & Executed & Served \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
    ]
    curve = [f"{k} & {sum(b <= k for b, _ in near)} & {differ_share([(b, d) for b, d in near if b <= k])} \\\\" for k in THRESHOLDS]
    near_table = [
        "\\begin{center}\\small",
        "\\begin{tabular}{rrr}\\toprule",
        "SimHash bits at most & Near pairs & Outputs differ (\\%) \\\\\\midrule",
        *curve,
        "\\bottomrule\\end{tabular}\\end{center}",
    ]
    lines += ["\\newcommand{\\RepBucketTable}{" + "\n".join(buckets) + "}", "\\newcommand{\\RepNearTable}{" + "\n".join(near_table) + "}"]
    (HERE / "repeats.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    plot(tasks, base, variant, per)


def older_versions(old: list[dict]) -> list[str]:
    """The variant's earlier versions, in the order they first ran (\\RepOldOne..., \\RepOldTwo...), and all of them
    (\\RepOld...): runs, calls answered from the cache, cache calls that hit the server's own command timeout, and runs
    that ended in an error (such as the benchmark's time limit)."""

    def stats(made: list[dict]) -> dict[str, int]:
        calls = [calls_of(Path(r["_folder"])) for r in made]
        return {
            "Runs": len(made),
            "Tasks": len({r["run"]["task"] for r in made}),
            "Served": sum(summary(classify(*found))["served"] for found in calls),
            "TimedOut": sum((c["output"] or "").startswith("error: timed out after") for found, _ in calls for c in found if c["name"].startswith("mcp__")),
            "Errors": sum(r["result"]["error"] is not None for r in made),
        }

    versions = sorted({r["run"]["harness_version"] for r in old}, key=lambda v: min(r["run"]["started_at"] for r in old if r["run"]["harness_version"] == v))
    groups = [("", old)] + [(DIGITS[i], [r for r in old if r["run"]["harness_version"] == v]) for i, v in enumerate(versions, 1)]
    lines = [f"\\newcommand{{\\RepOldVersions}}{{{len(versions)}}}"]
    for name, made in groups:
        lines += [f"\\newcommand{{\\{macro('Rep', 'Old', name, key)}}}{{{value}}}" for key, value in stats(made).items()]
    return lines


def plot(tasks: list[str], base: str, variant: str, per: dict) -> None:
    """Tool calls per run by task, split into first calls, near repeats and exact or normalized repeats: one panel per
    harness, on one scale, each bar labeled with its total. A cache can only answer the last part."""
    import matplotlib.pyplot as plt

    fig, panels = plt.subplots(1, 2, figsize=(7, 2.6), sharex=True, sharey=True)
    ys = list(range(len(tasks)))[::-1]
    parts = [("first", "first call", ("first",)), ("near", "near repeat", ("near",)), ("repeat", "exact or normalized repeat", ("exact", "normalized"))]
    highest = max(mean_of(per[t, h], "calls") for t in tasks for h in (base, variant))
    for axis, harness in zip(panels, (base, variant)):
        left = [0.0] * len(tasks)
        for part, label, keys in parts:
            widths = [sum(mean_of(per[t, harness], key) for key in keys) for t in tasks]
            axis.barh(ys, widths, 0.6, left=left, color=BUCKET_COLORS[part], edgecolor="white", linewidth=1, label=label)
            left = [a + b for a, b in zip(left, widths)]
        for y, total in zip(ys, left):
            axis.text(total + 0.08 * highest / 6, y, f"{total:.1f}", va="center", fontsize=7, color="#333333")
        axis.set_title(harness, fontsize=9, family="monospace")
        axis.tick_params(axis="y", length=0)
        axis.set_xlim(0, highest * 1.15)
        axis.set_xlabel("Tool calls per run", fontsize=8)
        axis.tick_params(axis="x", labelsize=7)
        axis.spines[["top", "right"]].set_visible(False)
        axis.grid(axis="x", color="#e6e6e6", linewidth=0.6)
        axis.set_axisbelow(True)
    panels[0].set_yticks(ys, tasks, fontsize=8)  # the panels share the y axis: the right one shows no labels
    panels[1].tick_params(axis="y", labelleft=False)
    panels[0].legend(fontsize=7, ncol=3, loc="lower left", bbox_to_anchor=(0.0, 1.12), frameon=False)
    fig.tight_layout(w_pad=1.0)
    fig.savefig(HERE / "repeats_plot.pdf", bbox_inches="tight")


def census(tasks: list[str], pairs: list[tuple[str, str]], grouped: dict) -> None:
    """census.tex: for each harness and model of pairs (the reference harnesses, with no cache), how often its runs repeat
    a call, over all the tasks: per run, the tool calls, the exact or normalized repeats, the reducible ones and their
    output's characters, the runs with any reducible repeat, the mean input tokens, and what a cache that answered every
    reducible repeat with a pointer could at most have saved, as a share of input: each reducible output, at about 4
    characters a token, once for every model call from the one after it to the run's last (e.g.
    \\CensusClaudeGeminiThreeOneFlashLiteReducible); \\CensusTable; and the largest of those shares, with its harness
    and model (\\CensusBoundMax, \\CensusBoundMaxHarness, \\CensusBoundMaxModel)."""
    lines, rows, bound_of = [], [], {}
    for harness, model in pairs:
        runs, inputs, bound = [], [], 0.0
        for task in tasks:
            for result in grouped[task, harness, model]:
                found = classify(*calls_of(Path(result["_folder"])))
                calls = result["efficiency"]["model_calls"]
                summed = summary(found)
                summed["reducible_chars"] = sum(r["chars"] for r in found if r.get("reducible"))
                runs.append(summed)
                inputs.append(result["efficiency"]["tokens"]["input"])
                for r in found:
                    if r.get("reducible") and r["model_call"] is not None:
                        bound += r["chars"] / 4 * max(calls - r["model_call"], 0)
        short = model.split("/")[-1]
        values = {
            "Runs": str(len(runs)),
            "Calls": f"{mean_of(runs, 'calls'):.1f}",
            "Repeats": f"{mean_of(runs, 'exact') + mean_of(runs, 'normalized'):.2f}",
            "Reducible": f"{mean_of(runs, 'reducible'):.2f}",
            "RunsReducible": str(sum(r["reducible"] > 0 for r in runs)),
            "ReducibleChars": f"{mean_of(runs, 'reducible_chars'):,.0f}",
            "Input": f"{mean(inputs):,.0f}" if inputs else "--",
            "Bound": f"{100 * bound / sum(inputs):.2f}" if inputs and sum(inputs) else "--",
        }
        lines += [f"\\newcommand{{\\{macro('Census', harness, short, key)}}}{{{value}}}" for key, value in values.items()]
        bound_of[harness, model] = values["Bound"]
        rows.append(
            f"\\texttt{{{tex(harness)}}} & {tex(short)} & {values['Runs']} & {values['Calls']} & {values['Repeats']} & {values['Reducible']} & "
            f"{values['RunsReducible']} & {values['ReducibleChars']} & {values['Input']} & {values['Bound']} \\\\"
        )
    table = [
        "\\begin{center}\\scriptsize\\setlength{\\tabcolsep}{2pt}",
        "\\begin{tabular}{llrrrrrrrr}\\toprule",
        " & & & \\multicolumn{3}{c}{Per run} & Runs with a & Reducible & Input & Most a cache \\\\",
        "Harness & Model & Runs & Tool calls & Repeats & Reducible & reducible one & chars per run & per run & could save (\\%) \\\\\\midrule",
        *rows,
        "\\bottomrule\\end{tabular}\\end{center}",
    ]
    lines.append("\\newcommand{\\CensusTable}{" + "\n".join(table) + "}")
    bounds = [(float(value), name) for name, value in bound_of.items() if value != "--"]
    if bounds:
        top, (harness, model) = max(bounds)
        lines += [
            f"\\newcommand{{\\CensusBoundMax}}{{{top:.2f}}}",
            f"\\newcommand{{\\CensusBoundMaxHarness}}{{{tex(harness)}}}",
            f"\\newcommand{{\\CensusBoundMaxModel}}{{{tex(model.split('/')[-1])}}}",
        ]
    (HERE / "census.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
