"""The tools: what they return, how big their outputs are, the generator, and the real MCP server."""

import json
import sys

import anyio
import pytest
from helpers import DATA, ROOT, SCENARIOS, case, report
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from slimconfig import build_output, plain_output

import verifier
from contract import ScenarioInput
from plugin import compute_uc_audit, get_expense_report
from plugin.tools_dev.generate import rendered

MAX_OUTPUT_CHARS = 3600  # json.dumps with spaces: under about 1k tokens


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_report_tool_returns_the_fixture_and_stays_small(scenario: str) -> None:
    given = build_output({"scenario": scenario}, ScenarioInput)
    made = get_expense_report(given)
    assert plain_output(made) == report(scenario)
    assert verifier.verify_output("get_expense_report", given, made, ".")["valid"] is True
    assert len(json.dumps(plain_output(made))) <= MAX_OUTPUT_CHARS
    assert 5 <= len(made.lines) <= 14


@pytest.mark.parametrize("scenario", SCENARIOS)
def test_the_reference_tool_is_the_hand_written_answer(scenario: str) -> None:
    given = build_output({"scenario": scenario}, ScenarioInput)
    key = compute_uc_audit(given)
    assert plain_output(key) == case(scenario)["expected"]
    assert verifier.verify_output("compute_uc_audit", given, key, ".")["valid"] is True


def test_no_tool_output_leaks_an_answer() -> None:
    for scenario in SCENARIOS:
        text = json.dumps(report(scenario))
        assert "reason" not in text and "reimbursable" not in text and "flag" not in text


def test_the_generator_reproduces_the_committed_scenarios() -> None:
    files = rendered()
    assert sorted(files) == sorted(path.name for path in (DATA / "scenarios").glob("*.json"))
    for name, text in files.items():
        assert (DATA / "scenarios" / name).read_text(encoding="utf-8") == text, name


def test_the_mcp_server_round_trip() -> None:
    async def run():
        params = StdioServerParameters(command=sys.executable, args=["-m", "plugin"], cwd=str(ROOT), env=None)
        async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
            await session.initialize()
            names = sorted(tool.name for tool in (await session.list_tools()).tools)
            reply = await session.call_tool("get_expense_report", {"scenario": "sacramento-policy-analyst"})
            key = await session.call_tool("compute_uc_audit", {"scenario": "sacramento-policy-analyst"})
            bad = await session.call_tool("get_expense_report", {"scenario": "mars-landing"})
            return names, reply, key, bad

    names, reply, key, bad = anyio.run(run)
    assert names == ["compute_uc_audit", "get_expense_report"]
    assert reply.structuredContent == report("sacramento-policy-analyst")
    assert key.structuredContent == case("sacramento-policy-analyst")["expected"]
    assert bad.isError is True
