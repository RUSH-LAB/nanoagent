import os
import sys
from pathlib import Path

import anyio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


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
            assert {t.name for t in tools.tools} == {"pin_canvas", "read_layers", "save_canvas"}
            task = {"case_id": "tutorial", "order": "forward", "background": "."}
            read = await session.call_tool("read_layers", task)
            assert not read.isError
            proposal = {
                "run": read.structuredContent["run"],
                "task": task,
                "grid": [list("BBB."), list("BRRR"), list("BRRR"), list("....")],
            }
            made = await session.call_tool("save_canvas", proposal)
            assert not made.isError
            assert made.structuredContent == proposal
            assert (tmp_path / "canvases" / (proposal["run"] + ".json")).is_file()

    anyio.run(run)
