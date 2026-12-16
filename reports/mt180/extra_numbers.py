"""The numbers make_numbers.py does not write: extra.tex (macros) and summary.tex, from the same runs and from the harness's own
cleaning code. Run after make_numbers.py, from the repo's top: uv run python reports/mt180/extra_numbers.py"""

import json
import sys
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "benchmark"))
sys.path.insert(0, str(ROOT / "harnesses/pi-cleaner"))
import plugins  # noqa: E402

sys.argv = ["server.py", "clean"]
import server  # noqa: E402

TASKS = {"rumor-traceback": "Rumor", "prompt-book": "Prompt", "allergy-table": "Allergy", "deposit-check": "Deposit", "bed-plan": "Bed"}
HARNESSES = {"codex": "Codex", "pi": "Pi", "pi-batch": "Batch", "pi-cleaner": "Cleaner"}
hashes = {task: plugins.task_code_hash(task) for task in TASKS}
runs = {}
for path in ROOT.glob("outputs/*/result.json"):
    r = json.loads(path.read_text(encoding="utf-8"))
    run = r["run"]
    if run["benchmark_version"] == plugins.benchmark_version() and hashes.get(run["task"]) == run["task_code_hash"]:
        runs[run["task"], run["harness"], run["case"]] = (r, path.parent)


def tokens(key):
    return runs[key][0]["efficiency"]["tokens"]["input"]


def extra_call(key):
    """Did the run call any tool besides read_folder and reading the skill?"""
    entries = json.loads((runs[key][1] / "transcript.json").read_text(encoding="utf-8"))["entries"]
    calls = [str(e["content"]) for e in entries if e["type"] == "assistant_tool_call"]
    return any("read_folder" not in c and "SKILL.md" not in c for c in calls)


def macro(name, value):
    return f"\\newcommand{{\\{name}}}{{{value}}}"


out, rows = [], []
for h, label in HARNESSES.items():
    every = [v[0] for k, v in runs.items() if k[1] == h]
    right = sum(bool(r["result"]["error"] is None and r["result"]["check"]["correct"]) for r in every)
    eff = [r["efficiency"] for r in every]
    rows.append(f"\\texttt{{{h}}} & {right} & {mean(e['tokens']['input'] for e in eff):,.0f} & {mean(e['tokens']['output'] for e in eff):,.0f} & {sum(e['cost_usd'] for e in eff):.2f} \\\\")
for task, name in TASKS.items():
    for h, label in HARNESSES.items():
        cases = [k for k in runs if k[0] == task and k[1] == h]
        out.append(macro(f"{name}{label}Tools", f"{mean(runs[k][0]['efficiency']['tool_calls'] for k in cases):.1f}"))
        out.append(macro(f"{name}{label}Input", f"{mean(tokens(k) for k in cases):,.0f}"))
    raw = short = 0
    for case in sorted((ROOT / "tasks" / task / "use-cases/files").iterdir()):
        named = list(server.files(case))
        repeats, cleaned = server.shortened(named)
        raw += len("\n\n".join(t for _, t in named))
        short += len("\n\n".join(repeats + [t for _, t in cleaned]))
    out.append(macro(f"{name}Shorter", f"{100 * (raw - short) / raw:.0f}"))
    ids = sorted({k[2] for k in runs if k[0] == task})
    quiet = [c for c in ids if not any(extra_call((task, h, c)) for h in ("pi-batch", "pi-cleaner"))]
    out.append(macro(f"{name}Quiet", len(quiet)))
    for h, label in (("pi-batch", "Batch"), ("pi-cleaner", "Cleaner")):
        out.append(macro(f"{name}{label}QuietInput", f"{mean(tokens((task, h, c)) for c in quiet):,.0f}"))
        out.append(macro(f"{name}{label}ExtraRuns", sum(extra_call((task, h, c)) for c in ids)))


def overall(h):
    return mean(tokens(k) for k in runs if k[1] == h)


out.append(macro("CleanerVsBatch", f"{100 * (overall('pi-cleaner') / overall('pi-batch') - 1):.0f}"))
out.append(macro("BatchBelowPi", f"{100 * (1 - overall('pi-batch') / overall('pi')):.0f}"))
(HERE / "extra.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
(HERE / "summary.tex").write_text("\n".join([*rows, "\\bottomrule"]) + "\n", encoding="utf-8")
print("wrote extra.tex and summary.tex")
