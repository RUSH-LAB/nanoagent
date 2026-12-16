"""Check local scoring equivalence, cache reuse and batch coverage on frozen inputs."""

import csv
import json
import sys
from contextlib import chdir
from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory
from time import process_time_ns
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "harnesses"
TASKS = ROOT / "tasks"
MCQ = TASKS / "noisy-mcq-grading"
sys.path[:0] = [str(TOOLS / "pi-combined"), str(MCQ / "verifiers")]
import batches  # noqa: E402
import choices  # noqa: E402
import marking  # noqa: E402


def scoring(folders, modes):
    started = process_time_ns()
    with patch.object(sys, "argv", ["choices.py", *modes]):
        for folder in folders:
            with chdir(folder / "workspace"):
                choices.grade()
    return (process_time_ns() - started) / 1e6


def main():
    for variant, files in {"order": [], "direct": ["choices"], "cache": ["choices"], "bloom": ["choices"],
                           "lsh": ["batches"], "context": ["pages"]}.items():
        for name in ["rpc", *files]:
            filename = f"{name}.py"
            if (TOOLS / f"pi-{variant}" / filename).read_bytes() != (TOOLS / "pi-combined" / filename).read_bytes():
                raise ValueError(f"Variant copy differs: {variant}/{filename}")

    with TemporaryDirectory() as temp:
        folders = []
        cells = unique = 0
        for source in sorted((MCQ / "use-cases/files").glob("0*")):
            run = Path(temp) / source.name
            folders.append(run)
            workspace = run / "workspace"
            workspace.mkdir(parents=True)
            for name in ["exam.txt", "key.csv", "responses.csv"]:
                (workspace / name).write_bytes((source / name).read_bytes())
            with (workspace / "responses.csv").open(newline="") as file:
                _, *rows = csv.reader(file)
            for column in list(zip(*rows, strict=True))[1:]:
                cells += len(column)
                unique += len({choices.clean(value.casefold().rsplit("final:", 1)[-1]) for value in column})
        print(f"{cells} cells, {cells-unique} cache hits")
        modes = [[], ["cache"], ["bloom"], ["cache", "bloom"]]
        times = {tuple(mode): [] for mode in modes}
        for i in range(20):
            for mode in modes[i % 4:] + modes[:i % 4]:
                times[tuple(mode)].append(scoring(folders, mode))
                for run in folders:
                    result = marking.check_file(run, marking.solve(run.name))
                    if not result["correct"]:
                        raise ValueError((mode, run.name, result))
        measurements = {
            "Cells": f"{cells:,}", "Hits": f"{cells-unique:,}",
        }
        for name, values in zip(["Direct", "Cache", "Bloom", "Both"], times.values(), strict=True):
            measurements[name + "Ms"] = f"{mean(values):.2f} / {median(values):.2f}"
            if name != "Direct":
                changes = [100*(1-v/b) for v, b in zip(values, times[()], strict=True)]
                measurements[name + "Change"] = f"{median(changes):.1f}"

    total = count = shared = 0
    for path in sorted((TASKS / "semantic-open-grading/use-cases/files").glob("*/papers.json")):
        for question in json.loads(path.read_text()):
            rows = question["responses"]
            groups = batches.group(rows)
            flat = [item for group in groups for item in group]
            if sorted(flat, key=lambda r: r["id"]) != sorted(rows, key=lambda r: r["id"]):
                raise ValueError(f"Lost or changed response in {path}")
            total += len(rows)
            count += len(groups)
            shared += sum(len(group) for group in groups if len(group) > 1)
    measurements.update(Responses=total, Batches=count, Grouped=shared)
    print(measurements)
    Path(__file__).with_name("draft-local.tex").write_text(
        "".join(r"\newcommand{\Local" + name + "}{" + str(value) + "}\n" for name, value in measurements.items())
    )


if __name__ == "__main__":
    main()
