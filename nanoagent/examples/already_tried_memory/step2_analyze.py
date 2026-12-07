"""Step 2: read step 1's grid back and turn it into the report's tables and main figure.

Every number comes from the cell records: the verdict (deterministic code) for success, the ATIF
``final_metrics`` for tokens, ``cell.json`` for wall time. Repeats are counted against the ground
truth, not the hook's own view: each plugin rebuilds its site from the seed, so every URL an act
call names maps to the page it renders, and a repeat is an act on a (page, action) the run had
already taken. The figure is a plain SVG, so the step needs no plotting library.
"""

from __future__ import annotations

import csv
import importlib
import json
import math
import random
import sys
from dataclasses import dataclass, fields
from pathlib import Path
from statistics import mean
from typing import Any

from omegaconf import MISSING
from slimconfig import Config, Folder, Layout, Output, Run, load_layout, load_output

from nanoagent.cli.plugin import PluginVerdict
from nanoagent.hooks.already_tried import PREFIX
from nanoagent.trajectory.atif import AtifTrajectory

sys.path.insert(0, str(Path(__file__).parent))
from step1_run_grid import Cell, GridLayout, Memory  # noqa: E402


@dataclass
class AnalyzeConfig(Config):
    # Step 1's run folder.
    grid: str = MISSING
    # Folder holding the plugin checkouts step 1 ran.
    plugins_dir: str = MISSING
    # The condition the others are compared with.
    baseline: str = MISSING
    # Task 0 reports the baseline on these seeds, trial 1.
    task0_seeds: list[int] = MISSING
    # Bootstrap resamples for the confidence intervals, and the resampling's seed.
    resamples: int = MISSING
    random_seed: int = MISSING


@dataclass
class Row(Output):
    """One cell, as the tables read it."""

    condition: str
    plugin: str
    task: str
    seed: int
    trial: int
    model: str
    success: bool
    # Why it failed: "not submitted" or the verifier's message; "" when it succeeded.
    failure: str
    input_tokens: int
    cached_tokens: int
    output_tokens: int
    wall_s: float
    acts: int
    # Acts the plugin ran on a (page, action) this run had already taken, and those that had failed.
    repeats: int
    failed_repeats: int
    # The hook's interventions: refused calls, insisted-on refusals, and notes before a model turn.
    blocked: int
    overrides: int
    notes: int
    # Notes that name an action an earlier attempt failed at (persisting conditions only).
    past_notes: int
    # Refusals of a pair neither this run took nor an earlier trial of the chain saw fail.
    false_blocks: int
    shortest: int


@dataclass
class Analysis(Output):
    rows: list[Row]


@dataclass
class AnalysisLayout(Layout):
    analysis: Analysis
    # cells.csv, task0.md, summary.md, paired.md and figure.svg.
    report: Folder


def _site_module(plugins_dir: str, plugin: str) -> Any:
    """The plugin's site builder; each plugin ships its own `plugin` package, so swap it in."""
    for name in [name for name in sys.modules if name == "plugin" or name.startswith("plugin.")]:
        del sys.modules[name]
    root = Path(plugins_dir) / plugin / "src"
    sys.path.insert(0, str(root))
    try:
        return importlib.import_module("plugin.site"), importlib.import_module("plugin.websim")
    finally:
        sys.path.remove(str(root))


def _acts(trajectory: AtifTrajectory) -> list[tuple[str, str, str]]:
    """Each act call in order: (url, action, what came back)."""
    steps = trajectory.steps
    out = []
    for step in steps:
        results = {r["source_call_id"]: r["content"] for r in ((step.get("observation") or {}).get("results") or [])}
        for call in step.get("tool_calls") or []:
            if call["function_name"] == "act":
                args = call["arguments"]
                out.append((args.get("url"), args.get("action"), str(results.get(call["tool_call_id"], ""))))
    return out


def _failed(content: str) -> bool:
    """Whether an act call's result is a failure: the plugin's error status, or a tool error."""
    try:
        return json.loads(content).get("status") == "error"
    except json.JSONDecodeError:
        return True


def _row(cells: Path, cell: Cell, site: Any, websim: Any, failed_before: set[tuple[str, str]]) -> Row:
    folder = cells / cell.condition / cell.plugin / f"seed{cell.seed}" / f"trial{cell.trial}"
    trajectory = load_output(str(folder / "messages.json"), AtifTrajectory)
    verdict = load_output(str(folder / "verdict.json"), PluginVerdict) if (folder / "verdict.json").is_file() else None
    metrics = trajectory.final_metrics
    index = websim.url_index(site)
    taken: set[tuple[str, str]] = set()
    failed: set[tuple[str, str]] = set()
    repeats = failed_repeats = blocked = overrides = false_blocks = 0
    refused: tuple[str, str] | None = None
    for url, action, content in _acts(trajectory):
        pid = index[url][0] if url in index else None  # an unknown url is the agent's own error
        pair = (pid, action)
        if content.startswith(PREFIX):
            blocked += 1
            refused = (url, action)
            if pid is not None and pair not in taken and pair not in failed_before:
                false_blocks += 1
            continue
        if refused == (url, action):
            overrides += 1
        refused = None
        if pid is None:
            continue
        if pair in taken:
            repeats += 1
            failed_repeats += pair in failed
        taken.add(pair)
        if _failed(content):
            failed.add(pair)
    failed_before |= failed
    user = [str(step.get("message")) for step in trajectory.steps if step.get("source") == "user"]
    notes = sum(PREFIX in message for message in user)
    past_notes = sum(PREFIX in message and "earlier attempt" in message for message in user)
    success = verdict is not None and verdict.valid
    failure = "" if success else ("not submitted" if verdict is None else verdict.message)
    return Row(
        cell.condition, cell.plugin, cell.task, cell.seed, cell.trial, cell.model, success, failure,
        metrics["total_prompt_tokens"], metrics.get("total_cached_tokens") or 0, metrics["total_completion_tokens"],
        cell.wall_s, len(_acts(trajectory)) - blocked, repeats, failed_repeats, blocked, overrides, notes,
        past_notes, false_blocks, websim.shortest_steps(site),
    )


def wilson(successes: int, n: int) -> tuple[float, float]:
    """95% Wilson score interval of a success rate."""
    if n == 0:
        return (0.0, 0.0)
    z, p = 1.96, successes / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (centre - half, centre + half)


def bootstrap(values: list[float], resamples: int, rng: random.Random) -> tuple[float, float]:
    """95% percentile bootstrap interval of a mean."""
    if not values:
        return (0.0, 0.0)
    means = sorted(mean(rng.choices(values, k=len(values))) for _ in range(resamples))
    return (means[int(0.025 * resamples)], means[int(0.975 * resamples) - 1])


class Analyze(Run):
    config: AnalyzeConfig
    layout: AnalysisLayout

    def main(self) -> None:
        grid = load_layout(self.config.grid, GridLayout)
        cells = Path(grid.cells)
        records = [load_output(str(cells / name / "cell.json"), Cell) for name in grid.grid.cells]
        rows: list[Row] = []
        for plugin in sorted({cell.plugin for cell in records}):
            site_module, websim = _site_module(self.config.plugins_dir, plugin)
            sites: dict[int, Any] = {}
            # Trials in order, so a persisting chain knows what its earlier trials saw fail.
            chain_failed: dict[tuple[str, int], set] = {}
            for cell in sorted((c for c in records if c.plugin == plugin), key=lambda c: (c.condition, c.seed, c.trial)):
                site = sites.setdefault(cell.seed, site_module.build_site(cell.seed))
                # Only a persisting chain carries failures from one trial to the next.
                failed_before = chain_failed.setdefault((cell.condition, cell.seed), set()) if cell.persist else set()
                rows.append(_row(cells, cell, site, websim, failed_before))
        self.layout.analysis = Analysis(rows=rows)
        report = Path(self.layout.report)
        self._csv(rows, report / "cells.csv")
        rng = random.Random(self.config.random_seed)
        (report / "task0.md").write_text(self._task0(rows))
        (report / "summary.md").write_text(self._summary(rows, rng))
        (report / "paired.md").write_text(self._paired(rows, rng))
        (report / "figure.svg").write_text(self._figure(rows, rng))

    @staticmethod
    def _csv(rows: list[Row], path: Path) -> None:
        names = [f.name for f in fields(Row)]
        with path.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(names)
            writer.writerows([getattr(row, name) for name in names] for row in rows)

    def _task0(self, rows: list[Row]) -> str:
        chosen = [r for r in rows if r.condition == self.config.baseline and r.trial == 1 and r.seed in self.config.task0_seeds]
        lines = [
            "| Task | Seed | Model | Cached tokens | Input tokens | Output tokens | Success | Failure | Latency (s) |",
            "|---|---|---|---|---|---|---|---|---|",
        ]
        for r in sorted(chosen, key=lambda r: (r.task, r.seed)):
            lines.append(f"| {r.task} | {r.seed} | {r.model} | {r.cached_tokens} | {r.input_tokens} | {r.output_tokens} | {'yes' if r.success else 'no'} | {r.failure or '-'} | {r.wall_s:.1f} |")
        return "\n".join(lines) + "\n"

    def _summary(self, rows: list[Row], rng: random.Random) -> str:
        lines = [
            "| Task | Memory | n | Success (95% CI) | Input tokens (95% CI) | Repeats | Blocked | Overrides | Notes | False blocks |",
            "|---|---|---|---|---|---|---|---|---|---|",
        ]
        groups: dict[tuple[str, str], list[Row]] = {}
        for r in rows:
            groups.setdefault((r.task, r.condition), []).append(r)
            groups.setdefault(("all tasks", r.condition), []).append(r)
        for (task, condition), group in sorted(groups.items(), key=lambda item: (item[0][0] == "all tasks", item[0])):
            wins = sum(r.success for r in group)
            low, high = wilson(wins, len(group))
            tokens = [r.input_tokens for r in group]
            tlow, thigh = bootstrap(tokens, self.config.resamples, rng)
            lines.append(
                f"| {task} | {condition} | {len(group)} | {wins / len(group):.2f} ({low:.2f}-{high:.2f}) | "
                f"{mean(tokens):.0f} ({tlow:.0f}-{thigh:.0f}) | {mean(r.repeats for r in group):.2f} | "
                f"{sum(r.blocked for r in group)} | {sum(r.overrides for r in group)} | {sum(r.notes for r in group)} | "
                f"{sum(r.false_blocks for r in group)} |"
            )
        return "\n".join(lines) + "\n"

    def _paired(self, rows: list[Row], rng: random.Random) -> str:
        """Each condition against the baseline on the same task, seed and trial."""
        base = {(r.plugin, r.seed, r.trial): r for r in rows if r.condition == self.config.baseline}
        lines = [
            f"| Memory | Pairs | Input tokens, change vs {self.config.baseline} (95% CI) | Repeats, change (95% CI) | Success, change |",
            "|---|---|---|---|---|",
        ]
        for condition in sorted({r.condition for r in rows} - {self.config.baseline}):
            pairs = [(r, base[(r.plugin, r.seed, r.trial)]) for r in rows if r.condition == condition and (r.plugin, r.seed, r.trial) in base]
            if not pairs:
                continue
            tokens = [r.input_tokens - b.input_tokens for r, b in pairs]
            repeats = [r.repeats - b.repeats for r, b in pairs]
            tlow, thigh = bootstrap(tokens, self.config.resamples, rng)
            rlow, rhigh = bootstrap(repeats, self.config.resamples, rng)
            wins = sum(r.success for r, _ in pairs) - sum(b.success for _, b in pairs)
            lines.append(f"| {condition} | {len(pairs)} | {mean(tokens):+.0f} ({tlow:+.0f} to {thigh:+.0f}) | {mean(repeats):+.2f} ({rlow:+.2f} to {rhigh:+.2f}) | {wins:+d} |")
        return "\n".join(lines) + "\n"

    def _figure(self, rows: list[Row], rng: random.Random) -> str:
        """Two panels, per task and memory: mean input tokens and mean repeats, with 95% CIs."""
        tasks = sorted({r.task for r in rows})
        conditions = [str(m) for m in Memory if any(r.condition == m for r in rows)]
        colors = ["#7f7f7f", "#1f77b4", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]
        step = 160
        width, panel, left, top = max(step * len(tasks) + 100, 110 * len(conditions) + 100), 260, 70, 40
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{2 * panel + 110}" font-family="sans-serif" font-size="11">']
        for p, (metric, title) in enumerate([("input_tokens", "Input tokens per task run"), ("repeats", "Repeated actions per task run")]):
            y0 = top + p * (panel + 30)
            stats = {}
            for task in tasks:
                for condition in conditions:
                    values = [float(getattr(r, metric)) for r in rows if r.task == task and r.condition == condition]
                    if values:
                        stats[(task, condition)] = (mean(values), *bootstrap(values, self.config.resamples, rng))
            peak = max((high for _, _, high in stats.values()), default=1.0) or 1.0
            height = panel - 40
            svg.append(f'<text x="{left}" y="{y0 - 10}" font-size="13" font-weight="bold">{title}</text>')
            svg.append(f'<line x1="{left}" y1="{y0 + height}" x2="{width - 20}" y2="{y0 + height}" stroke="#333"/>')
            for tick in range(5):
                value = peak * tick / 4
                y = y0 + height - height * tick / 4
                label = f"{value:.0f}" if peak >= 10 else f"{value:.1f}"
                svg.append(f'<text x="{left - 6}" y="{y + 4}" text-anchor="end">{label}</text><line x1="{left}" y1="{y}" x2="{width - 20}" y2="{y}" stroke="#eee"/>')
            bar = (step - 30) / max(len(conditions), 1)
            for t, task in enumerate(tasks):
                x0 = left + 10 + t * step
                svg.append(f'<text x="{x0 + (step - 30) / 2}" y="{y0 + height + 14}" text-anchor="middle" font-size="10">{task}</text>')
                for c, condition in enumerate(conditions):
                    if (task, condition) not in stats:
                        continue
                    value, low, high = stats[(task, condition)]
                    x, h = x0 + c * bar, height * value / peak
                    svg.append(f'<rect x="{x:.1f}" y="{y0 + height - h:.1f}" width="{bar - 2:.1f}" height="{h:.1f}" fill="{colors[c % len(colors)]}"/>')
                    xm = x + (bar - 2) / 2
                    svg.append(f'<line x1="{xm:.1f}" y1="{y0 + height - height * high / peak:.1f}" x2="{xm:.1f}" y2="{y0 + height - height * low / peak:.1f}" stroke="#000"/>')
        legend_y = 2 * panel + 80
        for c, condition in enumerate(conditions):
            svg.append(f'<rect x="{left + c * 110}" y="{legend_y}" width="12" height="12" fill="{colors[c % len(colors)]}"/><text x="{left + c * 110 + 16}" y="{legend_y + 10}">{condition}</text>')
        svg.append("</svg>")
        return "\n".join(svg) + "\n"


if __name__ == "__main__":
    Analyze().run()
