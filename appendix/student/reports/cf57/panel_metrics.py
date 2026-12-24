"""Summarize the first run per open-response case, with no model calls or changes to verdicts."""

import csv
import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT / "tasks/semantic-open-grading"
sys.path[:0] = [str(ROOT / "benchmark"), str(TASK / "verifiers")]
import panel  # noqa: E402
import plugins  # noqa: E402
from run import harness_version  # noqa: E402


def table():
    cases = [case.id for case in plugins.use_cases(TASK.name)]
    pattern = f"task-{TASK.name}--task-code-hash-{plugins.task_code_hash(TASK.name)}--benchmark-version-{plugins.benchmark_version()}--*/result.json"
    groups = defaultdict(dict)
    for path in sorted((ROOT / "outputs").glob(pattern)):
        result = json.loads(path.read_text())
        run = result["run"]
        if run["harness_version"] == harness_version(run["harness"]):
            groups[run["harness"], run["model"]].setdefault(run["case"], (path.parent, result))
    if not groups:
        raise ValueError("No current open-response runs")
    responses = sum(len(panel.targets(case)) for case in cases)
    yield ("| Model | Harness | Pass | Execution errors | Missing CSV | Invalid CSV | Exact | Accepted | MAE | Bias | Tokens/response | Seconds/response |")
    yield ("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for (harness, model), runs in sorted(groups.items(), key=lambda item: item[0][::-1]):
        if sorted(runs) != cases:
            raise ValueError(f"Incomplete case coverage for {harness} and {model}")
        errors = []
        accepted = passed = seconds = tokens = 0
        failed = missing = invalid = 0
        for case in cases:
            folder, result = runs[case]
            usage = result["efficiency"]
            seconds += usage["seconds"]["total"]
            tokens += usage["tokens"]["input"] + usage["tokens"]["output"]
            if result["result"]["error"] is not None:
                failed += 1
                continue
            verdict = result["result"]["check"]["correct"]
            path = folder / "workspace/grades.csv"
            if not path.exists() and not verdict:
                missing += 1
                continue
            try:
                scores = list(panel.evaluate(path, case))
            except (ValueError, csv.Error):
                if verdict:
                    raise
                invalid += 1
                continue
            correct = all(mark in allowed for _, _, mark, _, allowed in scores)
            if correct != verdict:
                raise ValueError(f"Packet verdict mismatch in {folder}")
            passed += correct
            errors.extend(mark - center for _, _, mark, center, _ in scores)
            accepted += sum(mark in allowed for _, _, mark, _, allowed in scores)
        quality = (f"{errors.count(0)}/{len(errors)} | {accepted}/{len(errors)} | {mean(map(abs, errors)):.3f} | {mean(errors):+.3f}"
                   if errors else "— | — | — | —")
        yield (f"| {model.split('/')[-1]} | {harness} | {passed}/{len(cases)} | {failed} | {missing} | {invalid} | "
              f"{quality} | {tokens / responses:,.1f} | {seconds / responses:.2f} |")


if __name__ == "__main__":
    print("\n".join(table()))
