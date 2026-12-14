"""Reuse plugin processes across tool-task calls (``WebConfig.reuse_plugin_sessions``).

By default every ``runner: tool`` call starts the plugin again (uv lock check, uv run, imports,
MCP handshake). The pool keeps one PluginSession per (plugin, workspace) and sends later calls to it.

Input, output and task verifiers still run on every call. If a reused process fails the output
check, it is closed and the call is retried in a new process. Plugins whose state changes an answer
without failing a check are not detected, so this is for stateless tools.

Agent/decide tasks and reference tools are not pooled.

Each session is opened and closed inside its own asyncio task, because an MCP stdio client has to
be closed by the task that opened it.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from nanoagent.plugin.manifest import PluginManifest
from nanoagent.plugin.runtime import PluginSession


class _Held:
    """A pooled session and the task that keeps it open."""

    def __init__(self, manifest: PluginManifest, workspace: Path, timeout: float) -> None:
        self.ready: asyncio.Future[PluginSession] = asyncio.get_running_loop().create_future()
        self.closing = asyncio.Event()
        self.lock = asyncio.Lock()
        self.task = asyncio.create_task(self._hold(manifest, workspace, timeout))

    async def _hold(self, manifest: PluginManifest, workspace: Path, timeout: float) -> None:
        try:
            async with PluginSession(manifest, workspace, timeout=timeout) as session:
                self.ready.set_result(session)
                await self.closing.wait()
        except BaseException as error:
            if not self.ready.done():
                self.ready.set_exception(error)
            if not isinstance(error, Exception):
                raise


class SessionPool:
    """Plugin sessions keyed by (plugin root, workspace), started on first use."""

    def __init__(self) -> None:
        self._held: dict[tuple[Path, Path], _Held] = {}
        self.launches = 0
        self.reuses = 0
        self.fallbacks = 0

    async def invoke(self, manifest: PluginManifest, tool: str, arguments: dict[str, Any], *, workspace: Path, timeout: float) -> dict[str, Any]:
        key = (manifest.root.resolve(), workspace.resolve())
        held = self._held.get(key)
        if held is not None and held.task.done():  # process exited, start a new one
            del self._held[key]
            held = None
        if held is None:
            return await self._call(key, self._launch(key, manifest, workspace, timeout), tool, arguments)
        self.reuses += 1
        try:
            return await self._call(key, held, tool, arguments)
        except RuntimeError as error:
            if not str(error).startswith("plugin output verification failed"):
                raise
        # reused process failed the output check: drop it and retry in a new one
        self.fallbacks += 1
        await self._retire(key, held)
        return await self._call(key, self._launch(key, manifest, workspace, timeout), tool, arguments)

    def _launch(self, key: tuple[Path, Path], manifest: PluginManifest, workspace: Path, timeout: float) -> _Held:
        held = self._held[key] = _Held(manifest, workspace, timeout)
        self.launches += 1
        return held

    async def _call(self, key: tuple[Path, Path], held: _Held, tool: str, arguments: dict[str, Any]) -> dict[str, Any]:
        try:
            session = await held.ready
        except Exception:
            if self._held.get(key) is held:
                del self._held[key]
            raise
        # one call at a time per process
        async with held.lock:
            return await session.invoke(tool, arguments)

    async def _retire(self, key: tuple[Path, Path], held: _Held) -> None:
        if self._held.get(key) is held:
            del self._held[key]
        held.closing.set()
        await asyncio.gather(held.task, return_exceptions=True)

    async def aclose(self) -> None:
        held, self._held = list(self._held.values()), {}
        for entry in held:
            entry.closing.set()
        await asyncio.gather(*(entry.task for entry in held), return_exceptions=True)


# pool used by tool tasks, if any
_active: SessionPool | None = None


def use_pool(pool: SessionPool | None) -> None:
    """Set the pool for tool tasks; None means start a process per call."""
    global _active
    _active = pool


def active_pool() -> SessionPool | None:
    return _active


__all__ = ["SessionPool", "active_pool", "use_pool"]
