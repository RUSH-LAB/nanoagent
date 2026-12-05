"""Run every task × harness × model in sweep.yaml, each run its own `./run.sh run` process.

    ./run.sh sweep                                              # everything sweep.yaml names
    ./run.sh sweep 'tasks=[bill-split]' 'harnesses=[pi,claude]'

Up to `max_parallel` runs go at once, each printing a line per case to this console; each case's record is its run folder.

OpenRouter reserves credit for every model call in flight, as much as the call could cost at its output limit,
and answers a call it cannot reserve for with a 402, which fails the run. Every harness makes one model call at a
time, so before any run starts the sweep checks that the OpenRouter key can pay now for one such call per run
going at once (:func:`check_credit`), and fails if it cannot.
"""

import json
import math
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from omegaconf import MISSING
from slimconfig import Config, load_config

import plugins
from run import Harness, Model, RunConfig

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


def check_credit(run: RunConfig, models: list[Model], parallel: int) -> None:
    """Fails unless the OpenRouter key can pay now for `parallel` model calls in flight at once, each the most one
    call can cost: at most max_output_tokens of output, its input filling the rest of the context window."""
    window, output = run.context_window, run.max_output_tokens
    call = max(max(window * prices.input, (window - output) * prices.input + output * prices.output) / 1e6 for prices in (run.prices[model] for model in models))
    headers = {"Authorization": f"Bearer {os.environ[run.openrouter.api_key_env]}"}

    def get(path: str) -> dict[str, Any]:
        with urlopen(Request(f"{run.openrouter.base_url}/{path}", headers=headers), timeout=60) as response:
            return json.load(response)["data"]

    credits, key = get("credits"), get("key")
    available = credits["total_credits"] - credits["total_usage"]
    if key["limit_remaining"] is not None:
        available = min(available, key["limit_remaining"])
    if available < parallel * call:
        raise SystemExit(
            f"OpenRouter can pay ${available:.2f} now (the account's credits, ${credits['total_credits']:.2f}, less ${credits['total_usage']:.2f} used"
            + ("" if key["limit_remaining"] is None else f"; the key's limit leaves ${key['limit_remaining']:.2f}")
            + f"), but {parallel} runs at once each keep a model call in flight, which OpenRouter reserves up to ${call:.2f} for"
            + f" ({output} output tokens): ${parallel * call:.2f}. Add credits, or set max_parallel to at most {max(0, math.floor(available / call))}."
        )


def main(config: SweepConfig) -> int:
    if config.max_parallel < 1:
        raise ValueError(f"max_parallel must be at least 1, not {config.max_parallel}")
    tasks = config.tasks or sorted(path.name for path in plugins.TASKS.iterdir() if path.is_dir() and any(path.glob("use-cases/*.json")))
    combos = [(task, harness.value, model.value) for task in tasks for harness in config.harnesses for model in config.models]
    check_credit(load_config(RunConfig, [str(HERE / "config.yaml")]), config.models, min(config.max_parallel, len(combos)))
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
        process = subprocess.Popen([str(plugins.ROOT / "run.sh"), "run", f"task={task}", f"harness={harness}", f"model={model}", f"repeats={config.repeats}"])
        running[process.pid] = (process, (task, harness, model))
    while running:
        reap()
    print(f"\n{len(combos) - len(failed)} succeeded · {len(failed)} failed" + "".join(f"\n  failed: {' · '.join(combo)}" for combo in failed) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(load_config(SweepConfig, [str(HERE / "sweep.yaml"), *sys.argv[1:]])))
