import os
import sys
from pathlib import Path

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from .helpers import TUTORIAL


def test_actual_mcp_connection(tmp_path):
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
            assert {t.name for t in tools.tools} == {"pin_fragments", "read_fragments", "save_reconstruction"}
            read = await session.call_tool("read_fragments", TUTORIAL)
            assert not read.isError
            assert set(read.structuredContent) == {"run", "task"}
            proposal = {
                **read.structuredContent,
                "status": "complete",
                "cells": [65, 66, 67, 68, 69, 70],
                "missing": [],
                "conflicts": [],
            }
            made = await session.call_tool("save_reconstruction", proposal)
            assert not made.isError
            assert made.structuredContent == proposal
            assert (tmp_path / "reconstructions" / (proposal["run"] + ".bin")).read_bytes() == b"ABCDEF"

    anyio.run(run)
