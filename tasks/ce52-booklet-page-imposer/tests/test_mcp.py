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
            assert {tool.name for tool in tools.tools} == {"pin_document", "read_layout", "save_booklet"}
            task = {"pages": ["a", "b", "c", "d"]}
            read = await session.call_tool("read_layout", task)
            assert not read.isError
            assert read.structuredContent["padded_pages"] == ["a", "b", "c", "d"]
            assert read.structuredContent["sheet_count"] == 1
            assert "slots" not in read.structuredContent
            proposal = {
                "run": read.structuredContent["run"],
                "task": task,
                "sheets": [{"sheet": 1, "front_left": "d", "front_right": "a", "back_left": "b", "back_right": "c"}],
            }
            output = await session.call_tool("save_booklet", proposal)
            assert not output.isError and output.structuredContent == proposal
            assert (tmp_path / "booklets" / (proposal["run"] + ".json")).is_file()

    anyio.run(run)
