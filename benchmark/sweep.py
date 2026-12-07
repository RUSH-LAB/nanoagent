"""Run every use case of every task × harness × model in sweep.yaml, each run its own `./run.sh run` process.

    ./run.sh sweep                                              # everything sweep.yaml names
    ./run.sh sweep 'tasks=[bill-split]' 'harnesses=[pi,claude]'

The unit of scheduling is one run: a (task, case, harness, model, repeat) that run.py has no finished run for
yet. The sweep starts them on one event loop, at most `max_parallel` at once, the next as soon as one ends, so
the cases of one task run at the same time like any other runs. Each run prints its line to this console; its
record is its run folder.

OpenRouter reserves credit for every model call in flight, as much as the call could cost at its output limit,
and answers a call it cannot reserve for with a 402, which fails the run. Every harness makes one model call at a
time, so before any run starts the sweep checks that the OpenRouter key can pay now for one such call per run
going at once (:func:`check_credit`), and fails if it cannot. Before any run starts it also fetches each of its
tasks' Python environments into plugins.ENV_CACHE (plugins.env_fetch), once per task, and fails if one cannot be
fetched; each run then builds its environment offline from there.
"""

import asyncio
import json
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from omegaconf import MISSING
from slimconfig import Config, load_config

import plugins
from run import OUTPUTS, Model, RunConfig, finished

HERE = Path(__file__).resolve().parent


@dataclass
class SweepConfig(Config):
    # Tasks in tasks/; empty runs every one.
    tasks: list[str] = MISSING
    # Provided harnesses (run.Harness) or variants of them (harnesses/<name>/harness.yaml).
    harnesses: list[str] = MISSING
    models: list[Model] = MISSING
    max_parallel: int = MISSING
    # Finished runs each case needs per harness and model; the sweep makes only the ones missing (run.finished).
    repeats: int = MISSING


def check_credit(run: RunConfig, models: list[Model], parallel: int) -> None:
    """Fails unless the OpenRouter key can pay now for `parallel` model calls in flight at once, each the most one
    call of the dearest model can cost: at most its max_output_tokens of output, its input filling the rest of its context window."""
    def most(model: Model) -> tuple[float, int]:
        settings = run.models[model]
        window, output, prices = settings.context_window, settings.max_output_tokens, settings.prices
        return max(window * prices.input, (window - output) * prices.input + output * prices.output) / 1e6, output

    call, output = max(most(model) for model in models)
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


# A run the sweep schedules: task, case, harness, model and which of the case's `repeats` runs it is.
Unit = tuple[str, str, str, str, int]


def units(config: SweepConfig) -> list[Unit]:
    """Every run the sweep makes: each case's runs past those finished (run.finished), up to `repeats`."""
    tasks = config.tasks or sorted(path.name for path in plugins.TASKS.iterdir() if path.is_dir() and any(path.glob("use-cases/*.json")))
    version = plugins.benchmark_version()
    todo = []
    for task in tasks:
        code = plugins.task_code_hash(task)
        for case in plugins.use_cases(task):
            for harness in config.harnesses:
                for model in config.models:
                    have = finished(task, code, version, case.id, harness, model.value)
                    todo += [(task, case.id, harness, model.value, repeat) for repeat in range(have + 1, config.repeats + 1)]
    return todo


def spent(todo: list[Unit], before: set[Path]) -> float:
    """What the runs of ``todo`` made since ``before`` (the result.json in outputs/ then) cost, from their result.json."""
    made = {unit[:4] for unit in todo}
    cost = 0.0
    for path in set(OUTPUTS.glob("*/result.json")) - before:
        result = json.loads(path.read_text(encoding="utf-8"))
        run = result["run"]
        if (run["task"], run["case"], run["harness"], run["model"]) in made:
            cost += result["efficiency"]["cost_usd"]
    return cost


async def sweep(todo: list[Unit], max_parallel: int, repeats: int) -> list[Unit]:
    """Every run of ``todo``, at most ``max_parallel`` at once: those that failed."""
    gate = asyncio.Semaphore(max_parallel)
    failed: list[Unit] = []

    async def one(unit: Unit) -> None:
        task, case, harness, model, repeat = unit
        async with gate:
            # The case id quoted: a key=value is read as YAML, which reads 001 as the number 1.
            process = await asyncio.create_subprocess_exec(str(plugins.ROOT / "run.sh"), "run", f"task={task}", f"case='{case}'", f"harness={harness}", f"model={model}", f"repeats={repeats}")
            if await process.wait():
                failed.append(unit)
        print(f"{task} · {case} · {harness} · {model} · run {repeat} of {repeats}: {'failed' if unit in failed else 'done'}", flush=True)

    await asyncio.gather(*(one(unit) for unit in todo))
    return failed


def main(config: SweepConfig) -> int:
    if config.max_parallel < 1:
        raise ValueError(f"max_parallel must be at least 1, not {config.max_parallel}")
    run = load_config(RunConfig, [str(HERE / "config.yaml")])
    if unknown := [model.value for model in config.models if model not in run.models]:
        raise ValueError(f"config.yaml's models has no {', '.join(unknown)}: add each there (README.md)")
    todo = units(config)
    for task in sorted({unit[0] for unit in todo}):
        print(f"fetching the environment of {task}", flush=True)
        plugins.env_fetch(plugins.use_cases(task)[0].env)
    check_credit(run, config.models, min(config.max_parallel, len(todo)))
    print(f"{len(todo)} runs to make, at most {config.max_parallel} at once", flush=True)
    before = set(OUTPUTS.glob("*/result.json"))
    failed = asyncio.run(sweep(todo, config.max_parallel, config.repeats))
    print(f"\n{len(todo) - len(failed)} succeeded · {len(failed)} failed · ${spent(todo, before):.2f} spent" + "".join(f"\n  failed: {' · '.join(map(str, unit))}" for unit in failed) + "\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(load_config(SweepConfig, [str(HERE / "sweep.yaml"), *sys.argv[1:]])))
