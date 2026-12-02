from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

import pytest

from nanoagent.core.agent import Agent, Reply, ToolCall
from nanoagent.core.tables import LEGEND, tabulate
from nanoagent.core.tool import Tool, ToolText


def _compact(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"))


def test_a_list_of_objects_becomes_columns_and_rows() -> None:
    games = [{"game": f"g{n:02}", "home_team": "Foxes", "away_team": "Lynx", "home_score": 70 + n} for n in range(12)]
    rows = ",".join(f'["g{n:02}","Foxes","Lynx",{70 + n}]' for n in range(12))
    assert tabulate(json.dumps({"season": "gcbl-2026", "games": games})) == (
        f'{LEGEND}\n{{"season":"gcbl-2026","games":{{"columns":["game","home_team","away_team","home_score"],"rows":[{rows}]}}}}'
    )


def test_a_key_that_is_null_in_every_row_is_named_once() -> None:
    games = [{"game": f"g{n:02}", "postponed_to": None, "home_score": 70 + n, "note": None} for n in range(12)]
    rows = ",".join(f'["g{n:02}",{70 + n}]' for n in range(12))
    assert tabulate(json.dumps(games)) == (f'{LEGEND}\n{{"columns":["game","home_score"],"null_columns":["postponed_to","note"],"rows":[{rows}]}}')


def test_tables_nest() -> None:
    games = [{"game": f"g{n}", "plays": [{"clock": clock, "team": "Foxes", "points": 2} for clock in range(6)]} for n in range(4)]
    plays = '{"columns":["clock","team","points"],"rows":[' + ",".join(f'[{clock},"Foxes",2]' for clock in range(6)) + "]}"
    rows = ",".join(f'["g{n}",{plays}]' for n in range(4))
    assert tabulate(json.dumps(games)) == f'{LEGEND}\n{{"columns":["game","plays"],"rows":[{rows}]}}'


@pytest.mark.parametrize(
    "text",
    [
        "",
        "Submitted.",
        "Error: ValueError: no such season",
        "12",
        '"a string"',
        '[1, 2',
        '{"a":1}',
        '{"a": 1}\n',
        '{"team": "Zürich"}',
    ],
)
def test_text_that_is_not_the_json_dumps_of_an_object_or_list_is_left_alone(text: str) -> None:
    assert tabulate(text) == text


@pytest.mark.parametrize(
    "value",
    [
        {"season": "gcbl-2026", "weeks": [1, 2, 3], "leader": {"team": "Foxes", "wins": 9}},
        # Too few rows for a table and its legend to be shorter.
        {"teams": [{"team": "Foxes", "wins": 3}, {"team": "Lynx", "wins": 2}]},
        # Not one list of records: other keys, another order, or a value that is no object.
        [{"team": "Foxes", "wins": n} if n % 2 else {"team": "Foxes", "losses": n} for n in range(40)],
        [{"team": "Foxes", "wins": n} if n % 2 else {"wins": n, "team": "Foxes"} for n in range(40)],
        [{"team": "Foxes", "wins": n} if n else "none" for n in range(40)],
        [{} for _ in range(40)],
    ],
)
def test_json_with_no_table_only_loses_its_whitespace(value: Any) -> None:
    assert tabulate(json.dumps(value)) == _compact(value)


@pytest.mark.parametrize(
    "pair",
    [
        # Shorter as the list it is,
        [{"a": 1}, {"a": 2}],
        # and no records: one row has a key more, or a key less, than the first.
        [{"a": 1}, {"a": 2, "b": 3}],
        [{"a": 1, "b": 3}, {"a": 2}],
    ],
)
def test_beside_a_table_a_list_that_is_none_stays_as_it_is(pair: list[dict[str, int]]) -> None:
    games = [{"game": f"g{n:02}", "home_team": "Foxes", "away_team": "Lynx", "home_score": 70 + n} for n in range(12)]
    text = tabulate(json.dumps({"games": games, "pair": pair}))
    assert text.startswith(f'{LEGEND}\n{{"games":{{"columns":') and text.endswith(f',"pair":{_compact(pair)}}}')


def test_a_value_nested_deeper_than_64_levels_gets_no_tables() -> None:
    def nested(levels: int) -> Any:
        value: Any = [{"game": f"g{n:02}", "home_team": "Foxes", "away_team": "Lynx", "home_score": 70 + n} for n in range(12)]
        for _ in range(levels):
            value = [value]
        return value

    # The records are level 64 under 62 lists and level 65 under 63.
    assert tabulate(json.dumps(nested(62))).startswith(LEGEND)
    assert tabulate(json.dumps(nested(63))) == _compact(nested(63))
    assert tabulate("[" * 600 + "1, 2" + "]" * 600) == "[" * 600 + "1,2" + "]" * 600


def test_text_nested_past_what_json_loads_is_left_alone() -> None:
    text = "[" * 200_000 + "1, 2" + "]" * 200_000
    assert tabulate(text) == text


def test_every_value_is_written_once_however_its_records_nest(monkeypatch: pytest.MonkeyPatch) -> None:
    from nanoagent.core import tables

    thread: dict[str, Any] = {"id": 0, "text": "first", "replies": []}
    for level in range(1, 21):
        thread = {"id": level, "text": "reply", "replies": [thread, {"id": -level, "text": "aside", "replies": []}]}

    def values(value: Any) -> int:
        return 1 + sum(values(item) for item in (value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()))

    written = []
    write = tables._write
    monkeypatch.setattr(tables, "_write", lambda value: written.append(None) or write(value))
    assert tabulate(json.dumps(thread)) == _compact(thread)
    assert len(written) <= values(thread)


def test_a_value_that_already_holds_an_object_with_columns_and_rows_gets_no_tables() -> None:
    games = [{"game": f"g{n:02}", "home_team": "Foxes", "away_team": "Lynx", "home_score": 70 + n} for n in range(12)]
    for sheet in ({"columns": ["a"], "rows": [[1]]}, {"columns": [], "null_columns": [], "rows": []}, {"columns": ["a"], "rows": [[1]], "next_page": 2}):
        value = {"games": games, "extra": [sheet]}
        assert tabulate(json.dumps(value)) == _compact(value)


_KEYS = ["game", "home_team", "away_team", "home_score", "away_score", "postponed_to", "venue", "note"]
_SCALARS = [None, None, True, False, 0, 7, -1.5, "", "Foxes", "Lynx", 'a "quoted", name', "2026-11-03T00:00:00Z"]


def _random_value(rng: random.Random, depth: int = 0) -> Any:
    kind = rng.random()
    if depth == 3 or kind < 0.25:
        return rng.choice(_SCALARS)
    keys = ["columns", "rows"] if rng.random() < 0.02 else rng.sample(_KEYS, rng.randint(0, 5))
    if kind < 0.4:
        return {key: _random_value(rng, depth + 1) for key in keys}
    if kind < 0.85:
        # Records, as a tool lists them: the same keys in each, some null in all.
        blank = set(rng.sample(keys, rng.randint(0, len(keys) // 2)))
        records = [{key: None if key in blank else _random_value(rng, depth + 1) for key in keys} for _ in range(rng.randint(0, 14))]
        if records and rng.random() < 0.1:
            # One of them with a key more or a key less: no records any more.
            odd = rng.choice(records)
            odd.pop(rng.choice(keys)) if keys and rng.random() < 0.5 else odd.update(extra=1)
        return records
    return [_random_value(rng, depth + 1) for _ in range(rng.randint(0, 4))]


def _read(text: str) -> Any:
    """The value a reader of ``text`` gets by following its legend."""
    legend, _, body = text.partition("\n")
    return _lists(json.loads(body)) if legend == LEGEND else json.loads(text)


def _lists(value: Any) -> Any:
    if isinstance(value, list):
        return [_lists(item) for item in value]
    if not isinstance(value, dict):
        return value
    if set(value) - {"null_columns"} == {"columns", "rows"}:
        nulls = dict.fromkeys(value.get("null_columns", []))
        return [{**dict(zip(value["columns"], _lists(row), strict=True)), **nulls} for row in value["rows"]]
    return {key: _lists(item) for key, item in value.items()}


def test_the_legend_shows_a_table_and_the_list_it_stands_for() -> None:
    shown, _, rest = LEGEND.partition(" stands for ")
    stands_for, _, nulls = rest.partition("; ")
    assert _lists(json.loads(shown[shown.index("{") :])) == json.loads(stands_for)
    assert nulls == 'each key in "null_columns" is null in every row.'


def test_every_table_reads_back_as_the_list_it_was_and_is_never_longer() -> None:
    rng = random.Random(1115)
    tables = nulls = 0
    for _ in range(2000):
        value = _random_value(rng, depth=rng.randint(0, 1))
        if not isinstance(value, (dict, list)):
            continue
        text = tabulate(json.dumps(value))
        assert _read(text) == value
        assert len(text) <= len(_compact(value))
        tables += text.startswith(LEGEND)
        nulls += '"null_columns":[' in text.removeprefix(LEGEND)
    # The values above are a test of tables only while many of them hold one.
    assert tables > 300 and nulls > 100


class _Standings(Tool):
    """List each team's record."""

    NAME = "standings"
    PARAMETERS = {"type": "object", "properties": {}}
    OUTPUT = json.dumps({"teams": [{"team": f"team-{n}", "wins": n, "losses": 20 - n, "streak": None} for n in range(12)]})

    def run(self) -> str:
        return self.OUTPUT


class _CallsThenAnswers:
    """A model that calls ``standings`` once and then answers, keeping what each request held."""

    def __init__(self) -> None:
        self.requests: list[list[dict[str, Any]]] = []

    async def query(self, messages, tools, on_delta=None, **_):
        self.requests.append([dict(message) for message in messages])
        if len(self.requests) == 1:
            return Reply(content=None, tool_calls=[ToolCall(id="call-1", name="standings", arguments="{}")])
        return Reply(content="team-11 leads")


class _Seen:
    """A hook module that keeps the output each tool call ended with."""

    def __init__(self) -> None:
        self.outputs: list[str | None] = []

    def after_tool(self, ctx) -> None:
        self.outputs.append(ctx.tool_output)


@pytest.mark.parametrize("tables", [False, True])
async def test_tables_change_the_tool_message_while_the_call_log_and_hooks_keep_the_tools_text(tables: bool) -> None:
    from nanoagent.core.hooks import Hooks

    model, seen = _CallsThenAnswers(), _Seen()
    result = await Agent(model, [_Standings()], system_prompt="s", tables=tables, hooks=Hooks([seen])).run("Who leads?")
    # The transcript's tool message is what the model read: the table, when tables is on.
    read = model.requests[1][-1]
    assert read == result.messages[3] == {"role": "tool", "tool_call_id": "call-1", "content": tabulate(_Standings.OUTPUT) if tables else _Standings.OUTPUT}
    assert read["content"].startswith(LEGEND) is tables
    assert [call["output"] for call in result.tool_calls] == seen.outputs == [_Standings.OUTPUT]
    assert result.answer == "team-11 leads"


class _Pictured(_Standings):
    """List each team's record, with a chart of it."""

    IMAGE = {"media_type": "image/png", "data": "iVBORw=="}

    def run(self) -> str:
        return ToolText(self.OUTPUT, images=[self.IMAGE])


async def test_a_tool_results_images_stay_on_its_message_when_tables_is_on() -> None:
    result = await Agent(_CallsThenAnswers(), [_Pictured()], system_prompt="s", tables=True).run("Who leads?")
    assert result.messages[3] == {"role": "tool", "tool_call_id": "call-1", "content": tabulate(_Standings.OUTPUT), "images": [_Pictured.IMAGE]}


def test_a_chat_session_takes_tables_from_its_config(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from nanoagent.cli.repl import app
    from nanoagent.runtime.config import AgentConfig, RunConfig
    from nanoagent.runtime.model import Model

    model = _CallsThenAnswers()
    monkeypatch.setattr(Model, "from_config", classmethod(lambda _cls, _cfg: model))
    monkeypatch.setattr(app, "build_prompt_and_tools", lambda *_: ("s", [_Standings()]))
    agent = AgentConfig(system_prompt="s", max_steps=5, cost_limit=None, token_limit=None, context_window=None, hooks=[], skills=None, context_files=[], events=None, tables=True)
    cfg = RunConfig(agent=agent, tools=[], tools_dir=None, allowed_tools=None, task="Who leads?", output=str(tmp_path / "chat.traj.json"))
    app.run_and_save(cfg, mode="yolo", confirm_exit=False, subdir="run")
    assert model.requests[1][-1]["content"] == tabulate(_Standings.OUTPUT)


async def test_a_profiles_runner_takes_tables_from_the_config(monkeypatch: pytest.MonkeyPatch) -> None:
    from nanoagent.harness import registry
    from nanoagent.harness.base import RunnerRequest
    from nanoagent.runtime import build
    from nanoagent.runtime.config import load_config_args
    from nanoagent.runtime.model import Model
    from nanoagent.web.config import WebConfig

    monkeypatch.chdir(Path(__file__).resolve().parents[1])
    monkeypatch.setenv("NANOAGENT_API_TOKEN", "a-token")
    model = _CallsThenAnswers()
    monkeypatch.setattr(Model, "from_config", classmethod(lambda _cls, _cfg: model))
    monkeypatch.setattr(build, "build_prompt_and_tools", lambda *_: ("s", [_Standings()]))
    cfg = load_config_args(WebConfig, ["web_cfg=deploy/railway/nanoagent.yaml", "agent.tables=true"])
    profile = registry.RunnerRegistry.from_config(cfg, cfg.profiles, cfg.default_profile).resolve("app-deepseek")
    await profile.runner.run(RunnerRequest(input="Who leads?"), lambda _event: None)
    assert model.requests[1][-1]["content"] == tabulate(_Standings.OUTPUT)


def test_a_configuration_keeps_its_fingerprint_until_tables_is_on(monkeypatch: pytest.MonkeyPatch) -> None:
    from nanoagent.harness import registry
    from nanoagent.runtime.config import load_config_args
    from nanoagent.web.config import WebConfig

    monkeypatch.chdir(Path(__file__).resolve().parents[1])
    monkeypatch.setenv("NANOAGENT_API_TOKEN", "a-token")
    hashed: list[dict[str, Any]] = []
    monkeypatch.setattr(registry, "_fingerprint_payload", lambda payload: hashed.append(payload) or payload)

    def fingerprint(*overrides: str) -> str:
        cfg = load_config_args(WebConfig, ["web_cfg=deploy/railway/nanoagent.yaml", *overrides])
        return registry.RunnerRegistry.from_config(cfg, cfg.profiles, cfg.default_profile).resolve("app-deepseek").configuration_fingerprint

    off, on = fingerprint(), fingerprint("agent.tables=true")
    assert off != on
    # Off, what is hashed does not name the switch, as before there was one.
    assert ["tables" in payload["definition"]["agent"] for payload in hashed] == [False, False, True, True]
