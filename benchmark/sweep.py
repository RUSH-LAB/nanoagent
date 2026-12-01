"""Run every task × harness × model in sweep.yaml, each run its own `./run.sh run` process, then sum them up.

    ./run.sh sweep                                              # everything sweep.yaml names
    ./run.sh sweep 'tasks=[bill-split]' 'harnesses=[pi,claude]'

Up to `max_parallel` runs go at once, each writing its output to outputs/logs/<task>/<model>/<harness>/run.log.
"""

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from omegaconf import MISSING
from slimconfig import Config, load_config

import plugins
import summary
from run import OUTPUTS, Harness, Model

HERE = Path(__file__).resolve().parent


@dataclass
class SweepConfig(Config):
    # Tasks in tasks/; empty runs every one.
    tasks: list[str] = MISSING
    harnesses: list[Harness] = MISSING
    models: list[Model] = MISSING
    max_parallel: int = MISSING
    # Finished runs each case needs per harness and model, passed to run.py, which skips those it has.
    repeats: int = MISSING


def main(config: SweepConfig) -> int:
    if config.max_parallel < 1:
        raise ValueError(f"max_parallel must be at least 1, not {config.max_parallel}")
    tasks = config.tasks or sorted(path.name for path in plugins.TASKS.iterdir() if path.is_dir() and any(path.glob("use-cases/*.json")))
    combos = [(task, harness.value, model.value) for task in tasks for harness in config.harnesses for model in config.models]
    # Each running process by its pid, kept until os.wait reaps it: a Popen dropped while its process runs
    # is reaped by subprocess itself at the next launch, and os.wait would then never see it.
    running: dict[int, tuple[subprocess.Popen[bytes], tuple[str, str, str]]] = {}
    failed: list[tuple[str, str, str]] = []

    def reap() -> None:
        pid, status = os.wait()
        _, combo = running.pop(pid)
        if os.waitstatus_to_exitcode(status):
            failed.append(combo)
        print(f"{' · '.join(combo)}: {'failed' if combo in failed else 'done'}", flush=True)

    for task, harness, model in combos:
        while len(running) >= config.max_parallel:
            reap()
        log = OUTPUTS / "logs" / task / model.replace("/", "_") / harness / "run.log"
        log.parent.mkdir(parents=True, exist_ok=True)
        with open(log, "w", encoding="utf-8") as out:
            process = subprocess.Popen([str(plugins.ROOT / "run.sh"), "run", f"task={task}", f"harness={harness}", f"model={model}", f"repeats={config.repeats}"], stdout=out, stderr=subprocess.STDOUT)
        running[process.pid] = (process, (task, harness, model))
        print(f"{task} · {harness} · {model}: pid {process.pid}, logging to {log}", flush=True)
    while running:
        reap()
    print(f"\n{len(combos) - len(failed)} succeeded · {len(failed)} failed" + "".join(f"\n  failed: {' · '.join(combo)}" for combo in failed) + "\n")
    summary.main()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(load_config(SweepConfig, [str(HERE / "sweep.yaml"), *sys.argv[1:]])))
