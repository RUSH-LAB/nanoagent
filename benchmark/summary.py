"""Sum every run in outputs/ up: one line per plugin, case, harness and model, also written to outputs/summary.json.

    ./run.sh summary
"""

import json
import sys

from slimconfig import load_output

from run import OUTPUTS, Result, outcome


def main() -> int:
    rows: dict[tuple[str, str, str, str], dict] = {}
    for path in sorted(OUTPUTS.glob("*/result.json")):
        result = load_output(str(path), Result)
        run, efficiency = result.run, result.efficiency
        row = rows.setdefault(
            (run["task"], run["case"], run["harness"], run["model"]),
            {"plugin": run["task"], "case": run["case"], "harness": run["harness"], "model": run["model"], "runs": 0, "correct": 0, "errors": 0, "latency_seconds": 0.0, "model_seconds": 0.0, "input_tokens": 0, "output_tokens": 0, "cost": 0.0},
        )
        row["runs"] += 1
        row["correct"] += outcome(result.result) == "right"
        row["errors"] += outcome(result.result) == "error"
        row["latency_seconds"] += efficiency["seconds"]["total"]
        row["model_seconds"] += efficiency["seconds"]["model"]
        row["input_tokens"] += efficiency["tokens"]["input"]
        row["output_tokens"] += efficiency["tokens"]["output"]
        row["cost"] += efficiency["cost_usd"]
    for row in rows.values():
        row["avg_latency_seconds"] = row.pop("latency_seconds") / row["runs"]
    OUTPUTS.mkdir(exist_ok=True)
    (OUTPUTS / "summary.json").write_text(json.dumps(list(rows.values()), indent=2) + "\n", encoding="utf-8")
    print(f"{'plugin':<24} {'case':<14} {'harness':<8} {'model':<34} {'runs':>5} {'correct':>8} {'errors':>7} {'avg latency':>12} {'model time':>11} {'tokens in/out':>18} {'cost':>9}")
    for row in rows.values():
        tokens = f"{row['input_tokens']:,}/{row['output_tokens']:,}"
        print(
            f"{row['plugin']:<24} {row['case']:<14} {row['harness']:<8} {row['model']:<34} {row['runs']:>5} {row['correct']:>8} {row['errors']:>7} {row['avg_latency_seconds']:>11.1f}s"
            f" {row['model_seconds']:>10.1f}s {tokens:>18} {'$' + format(row['cost'], '.4f'):>9}"
        )
    return 0


if __name__ == "__main__":
    if sys.argv[1:]:
        raise SystemExit(f"summary takes no arguments, not {' '.join(sys.argv[1:])}")
    sys.exit(main())
