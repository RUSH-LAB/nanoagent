"""The MCP server offers exactly the contract's tools with the contract's schemas, and fails cleanly."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from slimconfig import output_schema

from contract import TOOLS

ROOT = Path(__file__).resolve().parents[1]


def test_list_tools_matches_the_contract(tmp_path: Path) -> None:
    async def check() -> None:
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "plugin"],
            cwd=str(ROOT),
            env={**os.environ, "NANOAGENT_WORKSPACE": str(tmp_path), "PYTHONPATH": str(ROOT)},
        )
        async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
            await session.initialize()
            offered = {tool.name: tool for tool in (await session.list_tools()).tools}
            assert set(offered) == {tool.value for tool in TOOLS}
            for tool, (given, made) in TOOLS.items():
                assert offered[tool.value].inputSchema == output_schema(given)
                assert offered[tool.value].outputSchema == output_schema(made)
            # A tool call before any instance is set up in this run fails with a plain message, not a crash.
            result = await session.call_tool("list_files", {"path": "", "max_entries": 10})
            assert result.isError and "call start_instance first" in result.content[0].text
            # An instance the catalog does not offer is refused in plain words.
            result = await session.call_tool("start_instance", {"instance": "nobody__nothing-1"})
            assert result.isError and "not a SWE-bench Verified issue this plugin offers" in result.content[0].text

    anyio.run(check)
