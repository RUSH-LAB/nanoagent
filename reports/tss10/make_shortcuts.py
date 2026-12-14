"""Shortcut baselines for report section 4, from the tasks' own files and the runs in outputs/.
    python3 reports/tss10/make_shortcuts.py
It writes shortcuts.tex beside it: a \\Sc... macro for each number. Each case's expected answer is the verifier's
reason on a run it judged right (the verifier computes it from the case's fare file); the fare file is the case's
search_results.csv with its date placeholders blanked, which leaves the option suffixes, cabins and fares as they are.
A shortcut is scored against the expected answer: "cheapest" books the option with the lowest fare on any row,
"cheapest economy" the lowest economy or coach fare, "always refuse" refuses every case (scored as right on every
refusal, an upper bound, since the categories must match too). Position is where the booked option's first row sits
in the file. The no-handbook counts are the nanoagent-nohandbook runs on DeepSeek, per task."""

import csv
import io
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MODEL = "deepseek/deepseek-v4.1-flash-1017"


def tasks() -> list[str]:
    text = (HERE / "report.yaml").read_text(encoding="utf-8")
    block = text.split("tasks:", 1)[1].split("]", 1)[0]
    return [t.strip() for t in block.replace("[", "").replace("\n", " ").split(",") if t.strip()]


def fares(path: Path) -> tuple[list[str], list[tuple[float, str, str]]]:
    rows = list(csv.reader(io.StringIO(re.sub(r"\{\{[^}]*\}\}", "X", path.read_text(encoding="utf-8")))))
    head = rows[0]
    fare = next(i for i, h in enumerate(head) if re.search("usd", h, re.I))
    cabin = next((i for i, h in enumerate(head) if re.search("cabin", h, re.I)), None)
    out = []
    for r in rows[1:]:
        if r and re.sub("[^0-9.]", "", r[fare]):
            out.append((float(re.sub("[^0-9.]", "", r[fare])), r[0].split("-")[-1], r[cabin] if cabin is not None else ""))
    return head, out


def main() -> None:
    names = tasks()
    expected: dict[tuple[str, str], str] = {}
    nohandbook: dict[str, list[int]] = {t: [0, 0] for t in names}
    for path in sorted((ROOT / "outputs").glob("*/result.json")):
        r = json.loads(path.read_text(encoding="utf-8"))
        run, check = r["run"], r["result"].get("check") or {}
        if check.get("correct"):
            expected.setdefault((run["task"], run["case"]), check["reason"])
        if run["harness"] == "nanoagent-nohandbook" and run["model"] == MODEL and run["task"] in nohandbook:
            nohandbook[run["task"]][0] += bool(r["result"]["error"] is None and check.get("correct"))
            nohandbook[run["task"]][1] += 1
    n = booked = cheapest = economy = first = last = middle = 0
    schemas, options, words = set(), [], []
    for task in names:
        for case_file in sorted((ROOT / "tasks" / task / "use-cases").glob("0*.json")):
            case = json.loads(case_file.read_text(encoding="utf-8"))
            cid = case_file.stem
            answer = expected[(task, cid)]
            csv_file = next(v for k, v in case["files"].items() if k.endswith(".csv"))
            head, rows = fares(ROOT / "tasks" / task / csv_file)
            schemas.add(tuple(head))
            options.append(len({r[1] for r in rows}))
            words.append(len(case["prompt"].split()))
            n += 1
            if not answer.startswith("booked"):
                continue
            booked += 1
            oid = answer.split()[-1].split("-")[-1]
            ids = [r[1] for r in rows]
            if oid == ids[0]:
                first += 1
            elif oid == ids[-1]:
                last += 1
            else:
                middle += 1
            low = min(r[0] for r in rows)
            cheapest += any(r[1] == oid for r in rows if r[0] == low)
            eco = [r for r in rows if re.search("econ|coach", r[2], re.I)] or rows
            low = min(r[0] for r in eco)
            economy += any(r[1] == oid for r in eco if r[0] == low)
    per_task = [nohandbook[t][0] for t in names]
    values = {
        "Cases": n, "Booked": booked, "Refused": n - booked, "Cheapest": cheapest, "CheapestEconomy": economy,
        "AlwaysRefuse": n - booked, "First": first, "Middle": middle, "Last": last, "Schemas": len(schemas),
        "OptionsMin": min(options), "OptionsMax": max(options), "PromptMin": min(words), "PromptMax": max(words),
        "NohandbookRight": sum(per_task), "NohandbookRuns": sum(nohandbook[t][1] for t in names),
        "NohandbookTaskMin": min(per_task), "NohandbookTaskMax": max(per_task),
    }
    text = "".join(f"\\newcommand{{\\Sc{k}}}{{{v}}}\n" for k, v in values.items())
    (HERE / "shortcuts.tex").write_text(text, encoding="utf-8")
    print(text, end="")
    print(f"wrote shortcuts.tex in {HERE}")


if __name__ == "__main__":
    main()
