import glob
import json
import sys
from pathlib import Path

T = Path(sys.argv[1])
J = Path(sys.argv[2])
sys.path.insert(0, str(T / "verifiers"))
import bibcheck  # noqa: E402

for run in sorted(glob.glob("outputs/*bibtex-hallucination-check*")):
    if "version-0.5.5" not in run or not (Path(run) / "result.json").exists():
        continue
    res = json.loads((Path(run) / "result.json").read_text())
    if not res["result"]["check"] or res["result"]["check"]["correct"]:
        continue
    case = run.split("--case-")[1][:3]
    harness = run.split("--harness-")[1].split("--")[0]
    labels = {k.lower(): note for k, _, note in json.loads((J / f"labels_{case}.json").read_text())}
    exp = bibcheck.case_verdicts(case)
    got = bibcheck.answer_lines(run) or []
    gd = {line.split(":")[0].strip(): line for line in got}
    diffs = []
    for e in exp:
        k = e.split(":")[0]
        if gd.get(k, "").replace(" ", "") != e.replace(" ", ""):
            diffs.append(f"{k} [{labels.get(k.lower())}] want {e.split(': ')[1]} got {gd.get(k, 'MISSING')!r}")
    print(case, harness, len(got), "lines vs", len(exp), "| ", "; ".join(diffs))
