"""Run uv run reports/cf57/make_tables.py with both contributions merged."""
import csv
import json
import sys
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))
import plugins  # noqa: E402
from run import harness_version  # noqa: E402

MODEL = "deepseek/deepseek-v4.1-flash-1017"
EXAMS = {
    "exam-digitization": "Digitization",
    "noisy-mcq-grading": "Noisy MCQ",
    "semantic-open-grading": "Open responses",
    "regents-algebra-grading": "Algebra II",
    "regents-ela-grading": "ELA",
}
QUIZZES = {
    "dfa-quiz": "Finite automata", "regex-quiz": "Regular expressions", "pumping-quiz": "Pumping lemma",
    "cfg-quiz": "Context-free grammars", "tm-quiz": "Turing machines",
}


def collect():
    rows = {}
    retries = {}
    versions = {h: harness_version(h) for h in ("pi", "pi-automata", "pi-combined", "pi-context")}
    with (HERE / "attempts.csv").open() as source:
        for r in csv.DictReader(source):
            if r["model"] == MODEL and r["trial"] == "1" and r["harness"] in ("pi", "pi-combined"):
                rows[r["task"], r["harness"], r["case"]] = r
    for task in EXAMS | QUIZZES:
        code = plugins.task_code_hash(task)
        harnesses = ("pi-automata",) if task in EXAMS else ("pi", "pi-combined", "pi-context")
        for path in sorted((ROOT / "outputs").glob(f"task-{task}--task-code-hash-{code}--*/result.json")):
            data = json.loads(path.read_text())
            r = data["run"]
            h = r["harness"]
            if h not in harnesses or r["model"] != MODEL or r["benchmark_version"] != plugins.benchmark_version():
                continue
            if r["harness_version"] != versions[h]:
                continue
            result, usage = data["result"], data["efficiency"]
            entries = json.loads((path.parent / "transcript.json").read_text())["entries"]
            calls = [e["content"]["name"] for e in entries if e["type"] == "assistant_tool_call"
                     and e["content"]["name"].startswith("mcp__")]
            status = "error" if result["error"] is not None else "pass" if result["check"]["correct"] else "incorrect"
            key = (task, h, r["case"])
            if key in rows:
                if key not in {("pumping-quiz", "pi-context", "008"), ("tm-quiz", "pi-context", "005")}:
                    continue
                if rows[key]["status"] != "error":
                    raise ValueError(f"Expected an interrupted first attempt for {key}")
            target = retries if key in rows else rows
            target.setdefault(key, dict(
                r, status=status, variant_calls=" ".join(calls), seconds=usage["seconds"]["total"],
                cost_usd=usage["cost_usd"], input=usage["tokens"]["input"], output=usage["tokens"]["output"],
                model_calls=usage["model_calls"], tool_calls=usage["tool_calls"],
            ))
        for case in plugins.use_cases(task):
            for h in ("pi", "pi-combined", "pi-automata" if task in EXAMS else "pi-context"):
                r = rows[task, h, case.id]
                if (r["task_code_hash"], r["benchmark_version"], r["harness_version"]) != (
                    code, plugins.benchmark_version(), versions[h]
                ):
                    raise ValueError((task, h, case.id))
    if len(retries) != 2:
        raise ValueError("Both network retries are required")
    return rows, retries


def table(rows, tasks, harnesses):
    lines = []
    for group, label in [*tasks.items(), (None, "All five tasks")]:
        lines.append(rf"\taskrow{{9}}{{{label}}}")
        for h in harnesses:
            keys = [(t, c) for t, variant, c in rows if t in tasks and variant == h and (group is None or t == group)]
            runs = [rows[t, h, c] for t, c in keys]
            wins = losses = 0
            for (t, c), r in zip(keys, runs, strict=True):
                base = rows[t, "pi", c]["status"] == "pass"
                passed = r["status"] == "pass"
                wins += passed and not base
                losses += base and not passed
            times = [float(r["seconds"]) for r in runs]
            fields = [
                h, f'{sum(r["status"] == "pass" for r in runs)}/{len(runs)}',
                "--" if h == "pi" else f"{wins}/{losses}", f"{median(times):.1f}", f"{mean(times):.1f}",
                f'{mean(int(r["input"]) for r in runs):,.0f}', f'{mean(int(r["output"]) for r in runs):,.0f}',
                f'{100*mean(float(r["cost_usd"]) for r in runs):.2f}', str(sum(bool(r["variant_calls"]) for r in runs)),
            ]
            lines.append(" & ".join(fields) + r" \\")
        if tasks == QUIZZES:
            suffix = group.split("-")[0].title() if group else "All"
            lines.append(rf"\automataTrial{{{suffix}}}")
        lines.append(r"\midrule")
    return "\n".join(lines[:-1]) + "\n"


def write_csv(name, rows):
    with (HERE / name).open("w", newline="") as stream:
        fields = ("task case task_code_hash benchmark_version model harness harness_version started_at "
                  "status input output seconds cost_usd model_calls tool_calls variant_calls").split()
        writer = csv.DictWriter(stream, fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows[k] for k in sorted(rows))


if __name__ == "__main__":
    rows, retries = collect()
    write_csv("cases.csv", rows)
    write_csv("retries.csv", retries)
    (HERE / "exams.tex").write_text(table(rows, EXAMS, ("pi", "pi-combined", "pi-automata")))
    (HERE / "quizzes.tex").write_text(table(rows, QUIZZES, ("pi", "pi-combined", "pi-context")))
