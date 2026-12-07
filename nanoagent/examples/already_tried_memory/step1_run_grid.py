"""Step 1: run each plugin task under each memory condition, seed and trial; one record per cell.

A cell is one agent run of one task. Its folder, ``cells/<condition>/<plugin>/seed<S>/trial<T>/``,
holds ``cell.json`` (how it ended and how long it took), ``messages.json`` (the agent's
conversation as ATIF, tokens included) and, when the agent submitted, ``verdict.json``. A run that
ends without a submission is recorded too, with its conversation: it is a failure to count. Any
other error stops the grid; cells already recorded are skipped, so a rerun resumes where it stopped.

A condition is a list of hook YAMLs. A persisting one gets a Bloom filter file per plugin and seed,
shared by its trials in order: a trial starts with what the earlier trials of its seed tried.
"""

from __future__ import annotations

import asyncio
import dataclasses
import time
import uuid
from enum import StrEnum
from dataclasses import dataclass, field
from pathlib import Path

from omegaconf import MISSING, OmegaConf
from slimconfig import Config, Folder, Layout, Output, Run, Workspace, write_output

from nanoagent import __version__
from nanoagent.cli.plugin import PluginVerdict
from nanoagent.hooks.already_tried import PREFIX
from nanoagent.harness.nanoagent import NanoAgentConfig
from nanoagent.llm.gateway import GatewayConfig
from nanoagent.plugin import load_manifest
from nanoagent.plugin.tasks import TaskNotSubmitted, run_task
from nanoagent.plugin.verifier import Verification
from nanoagent.runtime.build import build_agent
from nanoagent.runtime.config import AgentDefinitionConfig, resolve_config
from nanoagent.trajectory.atif import AtifTrajectory, to_atif


class Plugin(StrEnum):
    DEAD_END_LOOP = "webmem-dead-end-loop"
    BROKEN_CHECKOUT = "webmem-broken-checkout"
    NOISY_CATALOG = "webmem-noisy-catalog"
    SEARCH_DEAD_LINKS = "webmem-search-dead-links"
    LINEAR_SIGNUP = "webmem-linear-signup"


class Memory(StrEnum):
    NONE = "none"
    EXACT = "exact"
    BLOOM = "bloom"
    BLOOM_SMALL = "bloom_small"
    BLOOM_BLOCK = "bloom_block"
    BLOOM_PERSIST = "bloom_persist"


@dataclass
class Condition(Config):
    # Its hook YAMLs ([] is the agent without memory).
    hooks: list[str] = MISSING
    # Whether its one Bloom filter is saved and carried across trials (see the module docstring).
    persist: bool = MISSING


@dataclass
class GridConfig(Config):
    # Folder holding one checkout per plugin, named by its id.
    plugins_dir: str = MISSING
    # Each plugin's task; its input is a SeedInput.
    tasks: dict[Plugin, str] = MISSING
    conditions: dict[Memory, Condition] = MISSING
    # The part of the grid this run covers, so a long grid can run in pieces into one folder.
    run_plugins: list[Plugin] = MISSING
    run_conditions: list[Memory] = MISSING
    seeds: list[int] = MISSING
    # Trial numbers to run, so a later session can add trials without rerunning earlier ones.
    trials: list[int] = MISSING
    # Cells run at once.
    parallel: int = MISSING
    # Seconds a plugin tool call may take.
    timeout: float = MISSING
    llm: GatewayConfig = field(default_factory=GatewayConfig)
    harness: NanoAgentConfig = field(default_factory=NanoAgentConfig)


@dataclass
class Cell(Output):
    condition: str
    plugin: str
    task: str
    seed: int
    trial: int
    model: str
    # Whether the condition carries its Bloom filter across trials.
    persist: bool
    # "submitted" or "not_submitted".
    outcome: str
    wall_s: float


@dataclass
class Grid(Output):
    # Every cell folder recorded so far, relative to `cells/`.
    cells: list[str]


@dataclass
class GridLayout(Layout):
    grid: Grid
    cells: Folder
    # The Bloom filters of the persisting conditions and their cells' hook YAMLs: the hook's state, no record.
    memory: Workspace


class RunGrid(Run):
    """Run the grid, `parallel` cells at a time."""

    config: GridConfig
    layout: GridLayout

    def main(self) -> None:
        # Conditions innermost: the cells a comparison pairs run back to back, so a session that
        # ends early leaves whole pairs, run under the same gateway load.
        names = [
            (str(condition), str(plugin), seed, trial)
            for plugin in self.config.run_plugins
            for seed in self.config.seeds
            for trial in self.config.trials
            for condition in self.config.run_conditions
        ]
        asyncio.run(self._run_all(names))
        # Every cell recorded in this folder, from this run or an earlier one on another part of the grid.
        recorded = sorted(path.parent.relative_to(self.layout.cells).as_posix() for path in Path(self.layout.cells).glob("*/*/*/*/cell.json"))
        self.layout.grid = Grid(cells=recorded)

    def _folder(self, condition: str, plugin: str, seed: int, trial: int) -> Path:
        return Path(self.layout.cells) / condition / plugin / f"seed{seed}" / f"trial{trial}"

    async def _run_all(self, names: list[tuple[str, str, int, int]]) -> None:
        gate = asyncio.Semaphore(self.config.parallel)
        # Trials of a persisting condition share a filter, so they run in order, one chain per seed.
        chains: dict[tuple[str, str, int], list[tuple[str, str, int, int]]] = {}
        for name in names:
            condition, plugin, seed, _ = name
            key = (condition, plugin, seed) if self.config.conditions[Memory(condition)].persist else name
            chains.setdefault(key, []).append(name)

        async def chain(cells: list[tuple[str, str, int, int]]) -> None:
            for cell in cells:
                async with gate:
                    await self._cell(*cell)

        await asyncio.gather(*(chain(cells) for cells in chains.values()))

    def _hooks(self, condition: str, plugin: str, seed: int, trial: int) -> list[str]:
        hooks = self.config.conditions[Memory(condition)].hooks
        if not self.config.conditions[Memory(condition)].persist:
            return hooks
        if len(hooks) != 1:
            raise ValueError(f"persisting condition {condition!r} needs exactly one hook YAML")
        spec = OmegaConf.load(resolve_config(hooks[0]))
        spec.persist = str(Path(self.layout.memory) / f"{condition}_{plugin}_seed{seed}.bloom")
        path = Path(self.layout.memory) / f"{condition}_{plugin}_seed{seed}_trial{trial}.yaml"
        OmegaConf.save(spec, path)
        return [str(path)]

    async def _cell(self, condition: str, plugin: str, seed: int, trial: int) -> None:
        folder = self._folder(condition, plugin, seed, trial)
        if (folder / "cell.json").is_file():
            return
        folder.mkdir(parents=True, exist_ok=True)
        manifest = load_manifest(Path(self.config.plugins_dir) / plugin)
        task = manifest.task(self.config.tasks[Plugin(plugin)])
        model = self.config.llm.runtime()
        hooks = self._hooks(condition, plugin, seed, trial)

        def make_agent(system_prompt: str):
            harness = dataclasses.replace(self.config.harness, hooks=hooks)
            return build_agent(
                AgentDefinitionConfig(
                    model=model,
                    agent=harness.runtime(system_prompt=system_prompt),
                    tools=[],
                    tools_dir=None,
                    allowed_tools=None,
                )
            )

        workspace = folder / "workspace"
        workspace.mkdir(exist_ok=True)
        verdict: Verification | None = None
        started = time.monotonic()
        try:
            outcome = await run_task(
                manifest,
                task,
                {"seed": seed},
                workspace,
                make_agent=make_agent,
                make_decider=None,
                timeout=self.config.timeout,
                on_event=lambda kind, data: None,
                stage=lambda _: None,
            )
            agent, verdict, result = outcome.agent, outcome.verdict, "submitted"
        except TaskNotSubmitted as stopped:
            agent, result = stopped.agent, "not_submitted"
        wall = time.monotonic() - started
        trajectory = to_atif(agent, session_id=str(uuid.uuid4()), harness="nanoagent", harness_version=__version__, model=model.model)
        write_output(str(folder / "messages.json"), AtifTrajectory.from_dict(trajectory))
        if verdict is not None:
            write_output(str(folder / "verdict.json"), PluginVerdict(task=task.id, **verdict.to_dict()))
        write_output(
            str(folder / "cell.json"),
            Cell(condition, plugin, task.id, seed, trial, model.model, self.config.conditions[Memory(condition)].persist, result, round(wall, 3)),
        )
        # One line per cell with what step 2 needs most, so a session that ends early keeps it on screen.
        metrics = trajectory["final_metrics"]
        calls = [c for step in trajectory["steps"] for c in (step.get("tool_calls") or []) if c["function_name"] == "act"]
        results = [r for step in trajectory["steps"] for r in ((step.get("observation") or {}).get("results") or [])]
        blocked = sum(str(r.get("content", "")).startswith(PREFIX) for r in results)
        notes = sum(PREFIX in str(step.get("message")) for step in trajectory["steps"] if step.get("source") == "user")
        past = sum("earlier attempt" in str(step.get("message")) for step in trajectory["steps"] if step.get("source") == "user")
        print(
            f"{condition:12s} {plugin:26s} seed {seed} trial {trial}: {result}{'' if verdict is None else (' valid' if verdict.valid else ' INVALID')} {wall:.0f}s"
            f" | in={metrics['total_prompt_tokens']} cached={metrics.get('total_cached_tokens') or 0} out={metrics['total_completion_tokens']}"
            f" acts={len(calls)} blocked={blocked} notes={notes} past={past}",
            flush=True,
        )


if __name__ == "__main__":
    RunGrid().run()
