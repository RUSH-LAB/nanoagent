"""A plugin as the benchmark sees it, and the loader that reads it under its spec.

The plugins in tasks/ are SHA-pinned packages written for the plugin host this benchmark split
from, so their files carry that host's name: the manifest file, its ``spec`` and the type tags
that name the spec's classes. :data:`LEGACY` is that name. The loader accepts exactly
:data:`SPEC` and reads a manifest's tags through :func:`typed_yaml`, which maps
:data:`LEGACY_TAG` to :data:`TAG`, the spec's classes here; any other spec or tag is refused.

:func:`load_manifest` loads a plugin under its spec's rules into one :class:`PluginManifest`, or
raises :class:`PluginError` listing every broken rule at once.
"""

from __future__ import annotations

import importlib
import re
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType
from typing import Any

from omegaconf import OmegaConf
from slimconfig import merge_specs

PLUGIN_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
# The name the pinned plugins in tasks/ were made under, the only place it is written.
LEGACY = "nanoagent"
MANIFEST = f"{LEGACY}.yaml"
# The one spec the benchmark runs, and its package.
SPEC = f"{LEGACY}.plugin/v0001"
SPECS = {SPEC: "taskbench.plugin.v0001"}
# A manifest's type tags name the spec's classes under LEGACY_TAG; they are TAG's here.
LEGACY_TAG = f"{LEGACY}.plugin.v0001."
TAG = "taskbench.plugin.v0001."
# The tool an agent task's agent submits the task's output with.
SUBMIT = "submit"
# What git, uv, Python and the test tools create in a checkout, and the coding agents' instructions
# (AGENTS.md, CLAUDE.md, GEMINI.md): allowed at the top level
# and anywhere else, never checked, never packed.
TOOL_ARTIFACTS = frozenset(
    {".git", ".venv", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache", ".DS_Store", "AGENTS.md", "CLAUDE.md", "GEMINI.md"}
)


class PluginError(ValueError):
    """A plugin breaks one or more rules; ``violations`` lists every one."""

    def __init__(self, root: Path, violations: list[str]) -> None:
        self.violations = violations
        lines = "\n".join(f"  - {violation}" for violation in violations)
        super().__init__(f"plugin {root} breaks the plugin rules:\n{lines}")


@dataclass(frozen=True)
class ToolDefinition:
    name: str
    description: str
    input_class: str  # the contract's input class, by name
    output_class: str
    input: dict[str, Any]  # its JSON Schema
    output: dict[str, Any]
    input_type: type = field(compare=False, repr=False)
    output_type: type = field(compare=False, repr=False)


@dataclass(frozen=True)
class TaskDefinition:
    id: str
    description: str
    runner: str  # "tool", "agent" or "decide"
    tools: tuple[str, ...]
    input_class: str
    input: dict[str, Any]
    output_class: str
    output: dict[str, Any]
    reference: str | None  # the tool whose output is pinned as the task's ground truth
    instructions: str
    input_type: type = field(compare=False, repr=False)
    output_type: type = field(compare=False, repr=False)


@dataclass(frozen=True)
class Permissions:
    network_hosts: tuple[str, ...]
    filesystem_write: tuple[str, ...]


@dataclass(frozen=True)
class Product:
    tagline: str
    summary: str
    highlights: tuple[str, ...]
    steps: tuple[str, ...]
    icon: str  # icon.svg as a data: URL, for an <img>, where an SVG cannot run anything


@dataclass(frozen=True)
class PluginManifest:
    root: Path
    spec: str  # the spec it follows, one of SPECS
    id: str
    name: str
    version: str
    status: str
    runtime: str
    command: tuple[str, ...]
    permissions: Permissions
    product: Product
    env: tuple[str, ...]
    tools: tuple[ToolDefinition, ...]
    tasks: tuple[TaskDefinition, ...]

    def task(self, task_id: str) -> TaskDefinition:
        try:
            return next(task for task in self.tasks if task.id == task_id)
        except StopIteration:
            known = ", ".join(task.id for task in self.tasks) or "none"
            raise KeyError(f"unknown task {task_id!r} (available: {known})") from None

    def tool(self, name: str) -> ToolDefinition:
        try:
            return next(tool for tool in self.tools if tool.name == name)
        except StopIteration:
            raise KeyError(f"unknown tool {name!r}") from None

    def public(self) -> dict[str, Any]:
        return {
            "spec": self.spec,
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "status": self.status,
            "runtime": {"type": self.runtime, "command": list(self.command)},
            "env": list(self.env),
            "permissions": {
                "network": {"hosts": list(self.permissions.network_hosts)},
                "filesystem": {"write": list(self.permissions.filesystem_write)},
            },
            "product": {
                "tagline": self.product.tagline,
                "summary": self.product.summary,
                "highlights": list(self.product.highlights),
                "steps": list(self.product.steps),
                "icon": self.product.icon,
            },
            "tools": [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "input": tool.input_class,
                    "output": tool.output_class,
                }
                for tool in self.tools
            ],
            "tasks": [
                {
                    "id": task.id,
                    "description": task.description,
                    "runner": task.runner,
                    "tools": list(task.tools),
                    "input": task.input_class,
                    "output": task.output_class,
                    "reference": task.reference,
                    "instructions": task.instructions,
                }
                for task in self.tasks
            ],
        }


def spec_module(spec: str) -> ModuleType:
    """The package of ``spec``, one of :data:`SPECS`."""
    return importlib.import_module(SPECS[spec])


def is_page_path(relative: str) -> bool:
    """Whether ``relative``, a path in ``ui/``, is the page's: ``index.html`` or in ``kit/``."""
    return relative == "index.html" or relative.split("/", 1)[0] == "kit"


def ui_files(ui: Path) -> list[Path]:
    """The plugin's own files in ``ui``."""
    return [path for path in sorted(ui.rglob("*")) if path.is_file() and not TOOL_ARTIFACTS & set(path.relative_to(ui).parts)]


@contextmanager
def typed_yaml(path: Path) -> Iterator[str]:
    """``path``, a plugin's YAML file, as a file whose type tags name :data:`TAG`'s classes, for slimconfig.

    Every tag must name the spec's classes as :data:`LEGACY_TAG` does; a file that already names
    :data:`TAG` is not one of the pinned plugins and is refused.
    """
    text = path.read_text(encoding="utf-8")
    if TAG in text:
        raise PluginError(path.parent, [f"{path.name} names {TAG}; a plugin names the spec's classes as {LEGACY_TAG}"])
    with TemporaryDirectory(prefix="taskbench-manifest-") as folder:
        typed = Path(folder) / path.name
        typed.write_text(text.replace(LEGACY_TAG, TAG), encoding="utf-8")
        yield str(typed)


def plugin_spec(root: Path) -> str:
    """The spec ``root``'s manifest declares, :data:`SPEC`, or :class:`PluginError`.

    The file is read unresolved, so a ``${oc.env:...}`` is not read here.
    """
    if not (root / MANIFEST).is_file():
        raise PluginError(root, [f"missing {MANIFEST}"])
    try:
        with typed_yaml(root / MANIFEST) as typed:
            head = OmegaConf.to_container(merge_specs([typed]), resolve=False)
    except PluginError:
        raise
    except Exception as error:  # noqa: BLE001 - every way the file fails is a violation
        raise PluginError(root, [f"{MANIFEST}: {type(error).__name__}: {error}"]) from None
    spec = head.get("spec") if isinstance(head, dict) else None
    if spec != SPEC:
        raise PluginError(root, [f"{MANIFEST} spec {spec!r} is not {SPEC}, the one spec the benchmark runs"])
    return spec


def load_manifest(source: str | Path) -> PluginManifest:
    """Load the plugin folder ``source`` under its spec's rules, or raise :class:`PluginError` naming every broken rule."""
    root = Path(source).expanduser().resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"plugin folder not found: {root}")
    return spec_module(plugin_spec(root)).load(root)
