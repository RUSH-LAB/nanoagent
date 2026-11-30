import os
import sys
from pathlib import Path

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from .helpers import TUTORIAL


def test_real_mcp_session(tmp_path):
    async def run():
        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "plugin"],
            cwd=str(Path(__file__).resolve().parents[1]),
            env={**os.environ, "NANOAGENT_WORKSPACE": str(tmp_path)},
        )
        async with stdio_client(params) as (reader, writer), ClientSession(reader, writer) as session:
            await session.initialize()
            tools = await session.list_tools()
            assert {t.name for t in tools.tools} == {"pin_level", "read_level", "save_replay"}
            read = await session.call_tool("read_level", TUTORIAL)
            assert not read.isError
            assert set(read.structuredContent) == {"run", "task", "grid"}
            proposal = {
                "run": read.structuredContent["run"],
                "task": TUTORIAL,
                "x": 5,
                "y": 1,
                "keys": 0,
                "coins": 1,
                "escaped": True,
                "grid": ["#######", "#....E#", "#..#..#", "#C....#", "#######"],
                "invalid_actions": [],
            }
            made = await session.call_tool("save_replay", proposal)
            assert not made.isError
            assert made.structuredContent == proposal
            assert (tmp_path / "replays" / (proposal["run"] + ".json")).is_file()

    anyio.run(run)
