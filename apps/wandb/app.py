"""Weights & Biases: the projects, runs, metrics, sweeps and reports that one account sees, and a new report.

The tools are 7 of the maker's own server (https://github.com/wandb/wandb-mcp-server, version 0.4.6, commit
e841b7e23f7553da26126095418fa35b6a0ac628, MIT, its LICENSE beside this file), with their names, descriptions, arguments and forms of answer, as
it runs on one's own computer ("local"). Left out: Weave traces and evaluations, agents, artifacts, registries, automations, integrations, the
search of the documentation, plots, diagnoses and logging an analysis as a run. The descriptions name some of those tools.

The rules are those of its source and of W&B's pages (docs.wandb.ai: the public API's Api.runs, "Log summary metrics", "Run states", "Visibility
scopes", read 2026-12-25):

  * filters are MongoDB's: a list such as tags matches by any item, and null and $ne match runs that lack the field. $contains looks for a part
    of a text. A run's name is its id. Runs come newest first unless ordered otherwise;
  * at most 1,000 items a call, 25 with whole summaries, configs or report texts; 100 keys; 5,000 rows of a history;
  * a summary holds the last value logged of each metric, unless the run set another, such as its best;
  * several metrics of a history come in one table, a row for each step with any of them. With another x_axis the metric must be on its row;
  * anyone sees an open or public project, only its team or owner another one. Reports are made by those, and in an open project by anyone.
    A report is there at once; its title takes no "/".

Refused by name: GraphQL (query, variables), $regex and any other operator, system metrics, artifacts, and a report's panels and plots_html.

Where they do not settle it, the choice made here is this:

  * what would only give a misleading empty answer is refused: a metric or config key no run of the project has, a text where the runs have
    numbers, an unknown state. $contains ignores case. A time is compared by $gt, $gte, $lt and $lte only;
  * in an order, runs with a number come first, then those with a text, then those without a value, in either direction; equals newest first.
    NaN and Infinity in a summary are texts, as in W&B's JSON, and neither more nor less than any number;
  * of more rows than samples, each metric keeps its lowest and highest value in each of equal stretches, the rarest metric first, if samples
    allows two rows a metric. Answers of more than 120,000 characters are thinned further. target_x with a tolerance finds the nearest row
    with the axis and any of the keys;
  * compare_runs compares every field that either run has when no keys are given, where the server picks 10 and 20, and rounds a delta to 6
    digits that count. field_pattern is a part of a field's name. report_name finds the reports whose title has all its words, or the id;
  * probe_project_tool gives no recommended next calls. A duration is from created_at to heartbeat_at. A project was updated when its newest
    run or report was;
  * an empty optional argument counts as left out.

The data file: ``user``, whose account it is; ``teams``, the other entities it belongs to; ``projects``, theirs and public ones of others, each
with its ``runs``, ``sweeps`` and ``reports``. SHAPES below names every field. Times are UTC, as 2026-02-10T09:15:00Z, and none is after now,
midnight at the start of the run's date.

  * a run's ``history`` is a table as CSV text, best kept in a file: the first column is _step, rising, the others the metrics, each cell a
    number, NaN, Infinity, -Infinity, or empty when it was not logged at that step. _runtime and _timestamp may be columns;
  * a run's ``summary`` gives only what differs from the last values logged, or was never logged. ``sweep`` is the id of one of the project's;
  * a report's ``text`` is Markdown.
"""

import base64
import csv
import hashlib
import json
import math
import re
from collections import Counter
from collections.abc import Callable
from datetime import UTC, datetime, time
from typing import Any
from urllib.parse import quote

from apps import App, ToolError, has, problem, terms

MOST, FULL, KEYS, ROWS, STEPS, SIZE = 1000, 25, 100, 5000, 100_000, 120_000
STATES = ("running", "finished", "failed", "crashed", "killed", "pending")
ODD = {"NaN": math.nan, "Infinity": math.inf, "-Infinity": -math.inf}
CURSOR = "mcp-query-v1:"
INCLUDE = {"project": (), "run": ("summary", "config", "sweep"), "runs": ("summary", "config", "sweep"), "sweep": ("config",), "sweeps": ("config",), "reports": ("spec",)}
# What filters and order may name, beside summary_metrics.<key> and config.<key>, and what it is of a run.
FIELDS = {
    "created_at": "created_at", "createdAt": "created_at", "heartbeat_at": "heartbeat_at", "heartbeatAt": "heartbeat_at", "updated_at": "heartbeat_at",
    "updatedAt": "heartbeat_at", "name": "id", "displayName": "display_name", "display_name": "display_name", "state": "state", "duration": "duration",
    "runtime": "duration", "group": "group", "jobType": "job_type", "job_type": "job_type", "host": "host", "username": "username", "user": "username",
    "tags": "tags", "sweep": "sweep",
}
TIMES = ("created_at", "heartbeat_at")
COMPARES = {"$gt": lambda have, want: have > want, "$gte": lambda have, want: have >= want, "$lt": lambda have, want: have < want, "$lte": lambda have, want: have <= want}
OPERATORS = ("$and", "$or", "$eq", "$ne", "$in", "$nin", "$exists", "$contains", *COMPARES)

STRING, FILLED, TEXTS, ANY = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "array", "items": {"type": "string", "pattern": r"\S"}}, {"type": "object"}
NAME, ID = STRING | {"pattern": "^[A-Za-z0-9_.-]+$"}, STRING | {"pattern": "^[A-Za-z0-9_-]+$"}
TIME = STRING | {"pattern": "^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}


def row(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": row(needed, maybe)}


SHAPES = {
    "runs": rows(
        {"id": ID, "display_name": FILLED, "state": STRING | {"enum": list(STATES)}, "username": NAME, "created_at": TIME, "heartbeat_at": TIME},
        {"group": FILLED, "job_type": FILLED, "tags": TEXTS, "host": FILLED, "sweep": ID, "config": ANY, "summary": ANY, "history": FILLED},
    ),
    "sweeps": rows(
        {"id": ID, "name": FILLED, "state": STRING | {"enum": ["PENDING", "RUNNING", "PAUSED", "FINISHED", "STOPPED", "CANCELED"]}, "method": STRING | {"enum": ["grid", "random", "bayes"]}, "created_at": TIME},
        {"description": FILLED, "expected_run_count": {"type": "integer", "minimum": 1}, "config": ANY},
    ),
    "reports": rows({"id": ID, "title": FILLED, "username": NAME, "created_at": TIME, "text": STRING}, {"description": FILLED}),
}
PROJECT = rows({"entity": NAME, "name": NAME, "visibility": STRING | {"enum": ["open", "public", "team", "restricted", "private"]}, "created_at": TIME}, {"description": FILLED, "tags": TEXTS, **SHAPES})
DATA = row({"user": row({"username": NAME}, {}), "projects": PROJECT}, {"teams": {"type": "array", "items": NAME}})


def wrong(message: str, field: str | None = None, error: str = "invalid_input") -> ToolError:
    return ToolError(json.dumps({"error": error, "message": message, **({"field": field} if field else {}), "retryable": False}, ensure_ascii=False))


def kind(value: Any) -> str:
    """What a filter compares a value as."""
    return "boolean" if isinstance(value, bool) else "number" if isinstance(value, int | float) else {str: "string", list: "list", dict: "map"}.get(type(value), "null")


def sound(value: Any) -> bool:
    """Whether every number in it is one JSON and a comparison can hold."""
    if isinstance(value, dict | list):
        return all(map(sound, value.values() if isinstance(value, dict) else value))
    return kind(value) != "number" or abs(value) < 2**63 or isinstance(value, float) and math.isfinite(value)


def table(text: str) -> list[dict]:
    """The rows of a history, each with what was logged at its step."""
    try:
        head, *lines = csv.reader(text.splitlines(), strict=True)
    except csv.Error as error:
        raise ValueError(f"history: is not CSV: {error}") from None
    if head[:1] != ["_step"] or len(set(head)) != len(head) or any(not name.strip() or name[0] == "_" and name not in ("_step", "_runtime", "_timestamp") for name in head):
        raise ValueError("history: its first line must be _step and the names of the metrics, each once")
    found = []
    for line in lines:
        if len(line) != len(head) or not all(cell in ODD or re.fullmatch(r"(-?[0-9]{1,18}(\.[0-9]+)?([eE][+-]?[0-9]{1,2})?)?", cell) for cell in line):
            raise ValueError(f"history: {','.join(line)[:80]!r} does not have a number or nothing for each column")
        found.append({name: ODD[cell] if cell in ODD else int(cell) if cell.lstrip("-").isdigit() else float(cell) for name, cell in zip(head, line, strict=True) if cell})
    if any(not math.isfinite(logged.get(name, 0)) for logged in found for name in ("_runtime", "_timestamp")):
        raise ValueError("history: _runtime and _timestamp must be finite numbers")
    steps = [logged.get("_step") for logged in found]
    if not all(type(step) is int and step >= 0 for step in steps) or steps != sorted(set(steps)):
        raise ValueError("history: _step must be whole numbers from 0, each more than the one before")
    return found


def reach(data: dict, path: str) -> tuple[bool, Any]:
    """Whether there is something at a dotted path, and what. A key may itself have dots."""
    if path in data:
        return True, data[path]
    for dot in (found.start() for found in re.finditer(r"\.", path)):
        if isinstance(inner := data.get(path[:dot]), dict) and (found := reach(inner, path[dot + 1:]))[0]:
            return found
    return False, None


def leaves(data: dict, before: str = "") -> dict[str, Any]:
    """Every value that is no map, by its dotted path."""
    found = {}
    for key, value in data.items():
        found |= leaves(value, f"{before}{key}.") if isinstance(value, dict) and value else {before + key: value}
    return found


def equal(have: Any, want: Any) -> bool:
    return kind(have) == kind(want) and have == want or isinstance(have, list) and any(equal(item, want) for item in have)


def evenly(items: list, most: int) -> list:
    """At most ``most`` of them, the first and the last among them."""
    if most >= len(items):
        return items
    return [items[round(at * (len(items) - 1) / max(most - 1, 1))] for at in range(most)]


def extremes(found: list[dict], at: list[int], key: str, most: int) -> set[int]:
    """At most ``most`` of the rows ``at``: the ones with the lowest and the highest value of each of equal stretches."""
    if most >= len(at) or most < 2:
        return set(at[:most])
    parts = [at[len(at) * part // (most // 2):len(at) * (part + 1) // (most // 2)] for part in range(most // 2)]
    return {best(part, key=lambda row: found[row][key]) for part in parts for best in (min, max)}


def thin(found: list[dict], most: int, keys: list[str]) -> list[dict]:
    """At most ``most`` rows, shared out so that each metric keeps its lowest and highest value, and one logged seldom all of them."""
    if len(found) <= most or not keys:
        return evenly(found, most)
    holding = {key: [at for at, logged in enumerate(found) if key in logged] for key in keys}
    chosen = {0, len(found) - 1} if most >= 2 * len(keys) + 2 else set()
    for left, key in enumerate(sorted(keys, key=lambda key: len(holding[key]))):
        chosen |= extremes(found, [at for at in holding[key] if at not in chosen], key, (most - len(chosen)) // (len(keys) - left))
    return [found[at] for at in sorted(chosen)]


class Wandb(App):
    def check_state(self) -> None:
        if found := problem(DATA, self.state, "the data", {}):
            raise ValueError(found)
        self.now = datetime.combine(self.today, time(), UTC)
        self.own = [self.state["user"]["username"], *self.state.get("teams", [])]
        self.projects = {(project["entity"], project["name"]): project for project in self.state["projects"]}
        if len(self.projects) != len(self.state["projects"]) or len(set(self.own)) != len(self.own):
            raise ValueError("a project or a team is there twice")
        self.runs: dict[tuple, dict[str, dict]] = {}
        for place, project in self.projects.items():
            where = "/".join(place)
            if place[0] not in self.own and project["visibility"] not in ("open", "public"):
                raise ValueError(f"{where}: belongs to others and is not public, so the account cannot see it")
            for name in SHAPES:
                items = project.get(name, [])
                if len({item["id"] for item in items}) != len(items):
                    raise ValueError(f"{where}: {name}: an id is there twice")
                for item in items:
                    if not project["created_at"] <= item["created_at"] <= item.get("heartbeat_at", item["created_at"]) or any(datetime.fromisoformat(item[field]) > self.now for field in TIMES if field in item):
                        raise ValueError(f"{where}: {name}: {item['id']}: is older than its project, ends before it begins, or is after the start of the run's date")
                    if not sound([item.get("config"), item.get("summary")]):
                        raise ValueError(f"{where}: {name}: {item['id']}: a number is too large or none")
            if datetime.fromisoformat(project["created_at"]) > self.now:
                raise ValueError(f"{where}: is after the start of the run's date")
            if unknown := {run["sweep"] for run in project.get("runs", []) if "sweep" in run} - {sweep["id"] for sweep in project.get("sweeps", [])}:
                raise ValueError(f"{where}: runs: no such sweep in the project: {sorted(unknown)}")
            self.runs[place] = {run["id"]: self.whole(run) for run in project.get("runs", [])}

    @staticmethod
    def whole(run: dict) -> dict:
        """A run with its history as rows, its whole summary and its duration."""
        history = table(run["history"]) if "history" in run else []
        last: dict[str, Any] = {}
        for logged in history:
            last |= logged
        last = {key: value if math.isfinite(value) else next(name for name, odd in ODD.items() if str(odd) == str(value)) for key, value in last.items()}
        begun, seen = (datetime.fromisoformat(run[field]) for field in TIMES)
        lasted = int((seen - begun).total_seconds())
        if history and (run["state"] == "pending" or last.get("_runtime", 0) >= lasted + 1):
            raise ValueError(f"runs: {run['id']}: has a history though it is pending, or one with a _runtime longer than from created_at to heartbeat_at")
        return run | {"history": history, "summary": last | run.get("summary", {}), "config": run.get("config", {}), "duration": lasted}

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        return {key: value for key, value in arguments.items() if value not in (None, "", [], {}) or key in tool["inputSchema"].get("required", [])}

    # Finding things.

    def project(self, entity: str, name: str) -> tuple[str, str]:
        if (entity, name) not in self.projects:
            raise wrong(f"There is no project {entity}/{name} that this account can see. query_wandb_entity_projects lists an entity's projects", error="resource_not_found")
        return entity, name

    def run(self, place: tuple[str, str], key: str) -> dict:
        if key not in self.runs[place]:
            named = [run["id"] for run in self.runs[place].values() if run["display_name"] == key]
            hint = f"that is the display name of {', '.join(named)}" if named else "query_wandb_tool with resource runs lists the run IDs"
            raise wrong(f"The requested W&B resource was not found: {'/'.join(place)} has no run with the ID {key!r}; {hint}", error="resource_not_found")
        return self.runs[place][key]

    @staticmethod
    def url(*parts: str) -> str:
        return "https://wandb.ai/" + "/".join(map(quote, parts))

    def fields(self, place: tuple[str, str], source: str) -> dict[str, str]:
        """The names and types of what the runs have in their config or summary."""
        found: dict[str, str] = {}
        for run in self.runs[place].values():
            for path, value in leaves(run[source]).items():
                if value is not None and not path.startswith(("_", "wandb" if source == "config" else "wandb/")):
                    found.setdefault(path, "number" if source == "summary" and value in list(ODD) else kind(value))
        return dict(sorted(found.items()))

    def reader(self, place: tuple[str, str], path: str, field: str) -> Callable[[dict], tuple[bool, Any]]:
        """What gives a run's value of a field that a filter or an order names, and whether it has one."""
        if path in FIELDS:
            return lambda run: (run.get(FIELDS[path]) is not None, run.get(FIELDS[path]))
        source, _, key = path.partition(".")
        source = {"summary_metrics": "summary", "config": "config"}.get(source, "") if key else ""
        if not source:
            raise wrong(f"{field}: {path!r} is not a field of a run: it is one of {', '.join(FIELDS)}, summary_metrics.<key> or config.<key>, and summary.<key> is not", field)

        def read(run: dict) -> tuple[bool, Any]:
            found = reach(run[source], key)
            # W&B's own form of a config key ends in .value.
            return found if found[0] or source == "summary" else reach(run[source], key.removesuffix(".value"))

        if self.runs[place] and not any(read(run)[0] for run in self.runs[place].values()):
            raise wrong(f"{field}: no run of {'/'.join(place)} has {path}. probe_project_tool lists the config and summary fields", field)
        return read

    # Filters and order.

    def condition(self, place: tuple[str, str], filters: Any, depth: int = 0) -> Callable[[dict], bool]:
        """The test that a run passes when it matches the filters."""
        if depth > 12 or not isinstance(filters, dict):
            raise wrong("filters must be maps of fields and operators, at most 12 deep", "filters")
        tests = []
        for path, want in filters.items():
            if path in ("$and", "$or"):
                if not isinstance(want, list) or not want:
                    raise wrong(f"filters: {path} takes a list of filters", "filters")
                parts = [self.condition(place, part, depth + 1) for part in want]
                tests.append(lambda run, parts=parts, join=all if path == "$and" else any: join(part(run) for part in parts))
                continue
            asked = want if isinstance(want, dict) and any(key.startswith("$") for key in want) else {"$eq": want}
            for name in [path] if path.startswith("$") else asked:
                if name not in OPERATORS or name in ("$and", "$or") or name == path:
                    raise wrong(f"filters: {name} is not supported here: a field comes first, then its operators, which are {', '.join(OPERATORS[2:])}; $and and $or take lists of filters. For a part of a text use $contains", "filters")
            read = self.reader(place, path, "filters")
            tests += [self.test(place, path, read, name, value) for name, value in asked.items()]
        return lambda run: all(test(run) for test in tests)

    def test(self, place: tuple[str, str], path: str, read: Callable, name: str, want: Any) -> Callable[[dict], bool]:
        """The test of one operator."""
        if name == "$exists":
            if not isinstance(want, bool):
                raise wrong(f"filters: {path}: $exists takes true or false", "filters")
            return lambda run: read(run)[0] == want
        of = FIELDS.get(path)
        if of in TIMES:
            if name not in COMPARES:
                raise wrong(f"filters: {path}: compare a time with $gt, $gte, $lt or $lte, as {{\"$gte\": \"2026-01-31T00:00:00Z\"}}", "filters")
            try:
                moment = datetime.fromisoformat(want)
            except (TypeError, ValueError):
                raise wrong(f"filters: {path}: {want!r} is not a time as 2026-01-31 or 2026-01-31T09:15:00Z", "filters") from None
            moment = moment if moment.tzinfo else moment.replace(tzinfo=UTC)
            return lambda run: COMPARES[name](datetime.fromisoformat(read(run)[1]), moment)
        if name in ("$in", "$nin") and not isinstance(want, list) or name in COMPARES and kind(want) not in ("number", "string") or name == "$contains" and not (isinstance(want, str) and want):
            raise wrong(f"filters: {path}: {name} takes {'a list' if name in ('$in', '$nin') else 'a text' if name == '$contains' else 'a number or a text'}, not {json.dumps(want)}", "filters")
        if of == "state" and name != "$contains":
            want = [item and str(item).lower() for item in want] if isinstance(want, list) else want and str(want).lower()
            if unknown := [item for item in (want if isinstance(want, list) else [want]) if item not in (None, *STATES)]:
                raise wrong(f"filters: there is no state {', '.join(map(str, unknown))}: a run is {', '.join(STATES)}", "filters")
        held = [value for run in self.runs[place].values() for value in [read(run)[1]] if value is not None]
        # A summary's NaN is a text that stands for a number.
        odd = list(ODD) if path.startswith("summary_metrics.") else []
        kinds = {"number" if value in odd else kind(value) for value in held} | {kind(item) for value in held if isinstance(value, list) for item in value}
        for item in want if name in ("$in", "$nin") else [want]:
            if held and item is not None and kind(item) not in kinds and (name in COMPARES or item not in odd):
                raise wrong(f"filters: {path} is a {' or '.join(sorted(kinds))} in this project's runs, and {json.dumps(item)} is a {kind(item)}", "filters")
        if name in COMPARES:
            return lambda run: any(kind(value) == kind(want) and value not in odd and COMPARES[name](value, want) for have in [read(run)[1]] for value in (have if isinstance(have, list) else [have]))
        if name == "$contains":
            return lambda run: any(isinstance(value, str) and want.casefold() in value.casefold() for have in [read(run)[1]] for value in (have if isinstance(have, list) else [have]))
        among = want if name in ("$in", "$nin") else [want]
        return lambda run: any(equal(read(run)[1], item) for item in among) == (name in ("$eq", "$in"))

    def ordered(self, place: tuple[str, str], found: list[dict], order: str) -> list[dict]:
        order = order.strip()
        read = self.reader(place, re.sub("^[+-]", "", order), "order")
        numbers, texts, none = [], [], []
        for run in sorted(sorted(found, key=lambda run: run["id"]), key=lambda run: run["created_at"], reverse=True):
            value = read(run)[1]
            if value is None or value in list(ODD):
                none.append(run)
            elif kind(value) == "number":
                numbers.append((value, run))
            else:
                texts.append((value if isinstance(value, str) else json.dumps(value), run))
        return [run for group in (numbers, texts) for _, run in sorted(group, key=lambda pair: pair[0], reverse=order.startswith("-"))] + none

    # Entities and projects.

    def list_entities_tool(self) -> dict:
        return {"entities": [{"name": name, "type": "team" if at else "user"} for at, name in enumerate(self.own)], "count": len(self.own)}

    def query_wandb_entity_projects(self, entity: str | None = None, max_projects: int = 50) -> dict:
        most, entities = min(max(max_projects, 1), 200), [entity] if entity else self.own[:5]
        held = {name: [project for project in self.state["projects"] if project["entity"] == name] for name in entities}
        if entity and entity not in self.own and not held[entity]:
            raise wrong(f"There is no entity {entity!r} with projects this account can see. list_entities_tool lists its own", "entity", "resource_not_found")
        shown = {name: [{key: self.about(project)[key] for key in ("name", "entity", "description", "visibility", "created_at", "updated_at", "tags")} for project in projects[:most]] for name, projects in held.items()}
        return {"projects": shown, "truncated": any(len(projects) > most for projects in held.values()) or not entity and len(self.own) > 5, "max_projects_per_entity": most}

    def about(self, project: dict) -> dict:
        place = project["entity"], project["name"]
        updated = max([project["created_at"], *(run["heartbeat_at"] for run in self.runs[place].values()), *(report["created_at"] for report in project.get("reports", []))])
        return {
            "id": "/".join(place), "name": place[1], "entity": place[0], "description": project.get("description"), "visibility": project["visibility"], "created_at": project["created_at"],
            "updated_at": updated, "tags": project.get("tags", []), "url": self.url(*place), "run_count": len(self.runs[place]),
        }

    def probe_project_tool(self, entity_name: str, project_name: str, sample_runs: int = 6, field_pattern: str | None = None, include_artifacts: bool = False) -> dict:
        place = self.project(entity_name, project_name)
        if include_artifacts:
            raise wrong("Artifacts are not supported: leave include_artifacts out", "include_artifacts")
        if sample_runs < 1:
            raise wrong("sample_runs must be a positive integer", "sample_runs")
        if field_pattern and re.search(r"[*%^$|\\()\[\]]", field_pattern):
            raise wrong("field_pattern is a part of a field's name, as loss, without wildcards or a regular expression", "field_pattern")
        runs, most = self.ordered(place, list(self.runs[place].values()), "-created_at"), min(sample_runs, 24)
        sample = runs if len(runs) <= most else runs[:(most + 1) // 2] + runs[len(runs) - most // 2:]
        config, summary = ([{"path": path, "type": of} for path, of in self.fields(place, source).items() if (field_pattern or "").casefold() in path.casefold()] for source in ("config", "summary"))
        return {
            "source": "wandb_selective_read", "entity": entity_name, "project": project_name, "workload_profile": "local", "run_count": len(runs),
            "state_counts": {state: sum(run["state"] == state for run in runs) for state in STATES}, "sampled_runs": len(sample), "run_samples": [self.shown(place, run) for run in sample],
            "sample_scope": {"strategy": "recent_and_oldest", "requested": sample_runs, "effective": most, "cap_applied": most < sample_runs, "project_exhaustive": len(sample) == len(runs)},
            "config_field_count_returned": len(config), "summary_field_count_returned": len(summary), "config_fields": config, "summary_fields": summary,
            "metric_families": dict(Counter(re.split("[/.]", field["path"])[0] for field in summary)),
            "field_inventory": {"pattern": field_pattern, "returned_count": len(config) + len(summary), "has_more": False, "project_exhaustive": not field_pattern},
            "has_history_in_sample": any(run["history"] for run in sample),
            "tags_in_sample": sorted({tag for run in sample for tag in run.get("tags", [])}), "groups_in_sample": sorted({run["group"] for run in sample if "group" in run}),
        }

    # Queries.

    def shown(self, place: tuple[str, str], run: dict, include: set[str] = frozenset(), summary_keys: list[str] | None = None, config_keys: list[str] | None = None) -> dict:
        item = {
            "id": run["id"], "display_name": run["display_name"], "state": run["state"], "entity": place[0], "project": place[1], "url": self.url(*place, "runs", run["id"]), "created_at": run["created_at"],
            "heartbeat_at": run["heartbeat_at"], "duration": run["duration"], "history_line_count": len(run["history"]), "group": run.get("group"), "job_type": run.get("job_type"),
            "tags": run.get("tags", []), "user": {"username": run["username"]},
        }
        for source, keys in (("summary", summary_keys), ("config", config_keys)):
            if keys:
                found = {key: reach(run[source], key) for key in keys}
                item[source] = {key: value for key, (there, value) in found.items() if there}
                if missing := [key for key, (there, _) in found.items() if not there]:
                    item[f"missing_{source}_keys"] = missing
            elif source in include:
                item[source] = run[source]
        if "sweep" in include:
            sweep = next((sweep for sweep in self.projects[place].get("sweeps", []) if sweep["id"] == run.get("sweep")), None)
            item["sweep"] = {"id": sweep["id"], "name": sweep["name"], "entity": place[0], "project": place[1], "url": self.url(*place, "sweeps", sweep["id"])} if sweep else None
        return item

    def swept(self, place: tuple[str, str], sweep: dict, include: set[str]) -> dict:
        return {
            "id": sweep["id"], "name": sweep["name"], "state": sweep["state"], "method": sweep["method"], "description": sweep.get("description"), "entity": place[0], "project": place[1],
            "expected_run_count": sweep.get("expected_run_count"), "run_count": sum(run.get("sweep") == sweep["id"] for run in self.runs[place].values()), "created_at": sweep["created_at"],
            "url": self.url(*place, "sweeps", sweep["id"]), **({"config": sweep.get("config", {})} if "config" in include else {}),
        }

    def reported(self, place: tuple[str, str], report: dict, include: set[str]) -> dict:
        return {
            "id": report["id"], "display_name": report["title"], "description": report.get("description"), "user": {"username": report["username"]}, "created_at": report["created_at"],
            "url": self.url(*place, "reports", f"{re.sub(r'[\W-]+', '-', report['title']).strip('-')}--{report['id']}"),
            **({"spec": {"blocks": [{"type": "markdown", "content": report["text"]}]}} if "spec" in include else {}),
        }

    def query_wandb_tool(
        self, order: str, limit: int, response_mode: str, max_items: int, items_per_page: int, entity_name: str = "", project_name: str = "", resource: str = "", run_id: str | None = None,
        sweep_id: str | None = None, report_name: str | None = None, filters: dict | None = None, include: list[str] | None = None, summary_keys: list[str] | None = None,
        config_keys: list[str] | None = None, cursor: str | None = None, query: str | None = None, variables: dict | None = None,
    ) -> dict:
        if query or variables or (max_items, items_per_page) != (100, 20):
            raise wrong("GraphQL (query, variables, max_items, items_per_page) is not supported here: use entity_name, project_name and resource with filters, order, summary_keys and config_keys", "query")
        if not (entity_name and project_name and resource):
            raise wrong(f"entity_name, project_name and resource are needed; resource is one of {', '.join(INCLUDE)}", "resource")
        for name, value, takers in (
            ("run_id", run_id, ("run",)), ("sweep_id", sweep_id, ("sweep",)), ("report_name", report_name, ("reports",)), ("filters", filters, ("runs",)), ("order", order.strip() != "-created_at", ("runs",)),
            ("summary_keys", summary_keys, ("run", "runs")), ("config_keys", config_keys, ("run", "runs")), ("response_mode 'count'", response_mode == "count", ("runs",)), ("cursor", cursor, ("runs", "sweeps", "reports")),
        ):
            if value and resource not in takers:
                raise wrong(f"{name} is supported only for resource={' or '.join(map(repr, takers))}", name.split()[0])
        if resource == "run" and not run_id or resource == "sweep" and not sweep_id:
            raise wrong(f"{resource}_id is required for resource='{resource}'", f"{resource}_id")
        if limit < 1:
            raise wrong("limit must be a positive integer", "limit")
        if unknown := set(include or ()) - set(INCLUDE[resource]):
            raise wrong(f"include: {', '.join(sorted(unknown))} is not supported for resource='{resource}'; allowed values: {list(INCLUDE[resource])}", "include")
        if response_mode == "count" and (include or summary_keys or config_keys or cursor):
            raise wrong("response_mode='count' does not accept include, summary_keys, config_keys or cursor", "response_mode")
        for name, keys in (("summary_keys", summary_keys), ("config_keys", config_keys)):
            self.few(name, keys)
        wanted, place = set(include or ()), self.project(entity_name, project_name)
        head = {"source": "wandb_selective_read", "resource": resource, "entity": entity_name, "project": project_name}
        if resource in ("project", "run", "sweep"):
            if resource == "sweep" and not any(sweep["id"] == sweep_id for sweep in self.projects[place].get("sweeps", [])):
                raise wrong(f"The requested W&B resource was not found: {entity_name}/{project_name} has no sweep with the ID {sweep_id!r}; resource sweeps lists them", "sweep_id", "resource_not_found")
            if resource == "project":
                item = self.about(self.projects[place])
            elif resource == "run":
                item = self.shown(place, self.run(place, run_id), wanted | {"summary"}, summary_keys, config_keys)
            else:
                item = next(self.swept(place, sweep, wanted) for sweep in self.projects[place]["sweeps"] if sweep["id"] == sweep_id)
            return head | {"item": item, "truncated": False}
        if resource == "runs":
            test = self.condition(place, filters or {})
            found = self.ordered(place, [run for run in self.runs[place].values() if test(run)], order)
            if response_mode == "count":
                return head | {"response_mode": "count", "total_count": len(found), "project_exhaustive": True}
        else:
            found = sorted(self.projects[place].get(resource, []), key=lambda item: item["created_at"], reverse=True)
            if report_name:
                found = [report for report in found if report["id"] == report_name or terms(report_name) and all(has(term, report["title"]) for term in terms(report_name))]
        if limit > FULL and ("summary" in wanted and not summary_keys or "config" in wanted and not config_keys or "spec" in wanted):
            raise wrong(f"local collection details require limit<={FULL}; use summary_keys/config_keys for projected run fields", "limit")
        bound = hashlib.sha256(json.dumps([place, resource, filters, order, report_name, sorted(wanted), summary_keys, config_keys]).encode()).hexdigest()[:24]
        start, most = self.after(cursor, bound, found), min(limit, MOST)
        page, more = found[start:start + most], start + most < len(found)
        form = (lambda run: self.shown(place, run, wanted, summary_keys, config_keys)) if resource == "runs" else (lambda item: (self.swept if resource == "sweeps" else self.reported)(place, item, wanted))
        return head | {
            "items": [form(item) for item in page], "returned_count": len(page), "count": len(page), "total_count": len(found), "has_more": more, "requested_limit": limit, "limit": most, "limit_clamped": limit > most,
            "next_cursor": CURSOR + base64.urlsafe_b64encode(f"{page[-1]['id']} {bound}".encode()).decode() if more else None, "project_exhaustive": not cursor and not more, "truncated": more,
        }

    @staticmethod
    def few(name: str, keys: list[str] | None) -> None:
        if keys and (len(keys) > KEYS or not all(key.strip() for key in keys)):
            raise wrong(f"{name} must contain 1-{KEYS} non-empty strings", name)

    @staticmethod
    def after(cursor: str | None, bound: str, found: list[dict]) -> int:
        """Where the page begins: behind the last item of the page that gave the cursor."""
        if not cursor:
            return 0
        for at, item in enumerate(found, 1):
            if cursor == CURSOR + base64.urlsafe_b64encode(f"{item['id']} {bound}".encode()).decode():
                return at
        raise wrong("cursor does not match this collection query: reuse next_cursor with the same resource, filters, order, include and keys, or leave it out", "cursor", "invalid_cursor")

    # Metrics over time.

    def get_run_history_tool(
        self, entity_name: str, project_name: str, run_id: str, samples: int, x_axis: str, stream: str, keys: list[str] | None = None, min_step: int | None = None, max_step: int | None = None,
        target_x: float | None = None, tolerance: float | None = None,
    ) -> dict:
        if stream == "system":
            raise wrong("System metrics are not supported: only the default stream is", "stream")
        if samples < 1:
            raise wrong("samples must be a positive integer", "samples")
        self.few("keys", keys)
        if (min_step or 0) < 0 or (max_step or 0) < 0 or None not in (min_step, max_step) and not min_step <= max_step < min_step + STEPS:
            raise wrong(f"min_step and max_step must be 0 or more, max_step not less than min_step, and at most {STEPS} steps apart", "max_step")
        if target_x is not None and (min_step, max_step) != (None, None):
            raise wrong("target_x cannot be combined with min_step or max_step", "target_x")
        if tolerance is not None and (target_x is None or not 0 <= tolerance < math.inf) or target_x is not None and not math.isfinite(target_x):
            raise wrong("tolerance must be a finite non-negative number and requires target_x, a finite number", "tolerance")
        run, asked = self.run(self.project(entity_name, project_name), run_id), list(dict.fromkeys(keys or []))
        logged = {name: None for line in run["history"] for name in line}
        if x_axis not in logged and logged:
            raise wrong(f"x_axis: the run did not log {x_axis!r}. It logged {', '.join(logged)}", "x_axis")
        columns, found, odd = ["_step", x_axis, *asked] if asked else list(logged), [], Counter()
        scanned = [line for line in run["history"] if (min_step or 0) <= line["_step"] and (max_step is None or line["_step"] <= max_step)]
        for line in scanned:
            odd.update(key for key in columns if not math.isfinite(line.get(key, 0)))
            kept = {key: line[key] for key in dict.fromkeys(columns) if key in line and math.isfinite(line[key])}
            if x_axis in kept and (not asked or any(key in kept for key in asked)):
                found.append(kept)
        if target_x is not None:
            near = sorted(found, key=lambda line: abs(line[x_axis] - target_x))[:1]
            if not near or abs(near[0][x_axis] - target_x) > max(tolerance or 0, 1e-9):
                close = f" The nearest is {near[0][x_axis]}: pass that, or a tolerance." if near else ""
                raise wrong(f"No logged {x_axis!r} value matched target {target_x}.{close}", "target_x", "target_not_logged")
            found = near
        most, metrics = min(samples, ROWS), asked or [name for name in logged if name[0] != "_"]
        shown = thin(found, most, metrics)
        while len(json.dumps(shown)) > SIZE:
            most = int(len(shown) * 0.85 * SIZE / len(json.dumps(shown)))
            shown = thin(found, most, metrics)
        observed, returned = ({key: sum(key in line for line in part) for key in asked} for part in (found, shown))
        missing, whole = [key for key in asked if not observed[key]], len(shown) == len(found)
        return {
            "rows": shown, "run_id": run_id, "run_name": run["display_name"], "run_state": run["state"], "total_steps": run["history"][-1]["_step"] if run["history"] else -1, "sampled_points": len(shown),
            "keys_returned": sorted({key for line in shown for key in line if key != "_step"}), "requested_keys": asked, **({"join": "outer"} if len(asked) > 1 and target_x is None else {}),
            "matching_rows": len(found), "key_row_counts": {key: {"observed": observed[key], "returned": returned[key]} for key in asked}, "unobserved_keys": missing, "missing_keys": missing,
            "keys_omitted_by_limits": [key for key in asked if observed[key] and not returned[key]], "key_counts_exact": True, "non_finite_counts": dict(odd), "exact": whole, "sampled": not whole,
            "requested_samples": samples, "effective_samples": most, "rows_scanned": len(scanned), "stream": stream, "x_axis": x_axis,
            "coverage": {"first_x": shown[0][x_axis] if shown else None, "last_x": shown[-1][x_axis] if shown else None, "requested_min_step": min_step, "requested_max_step": max_step, "target_x": target_x, "tolerance": tolerance},
            "truncated": most < samples and not whole,
        }

    def compare_runs_tool(
        self, entity_name: str, project_name: str, run_id_a: str, run_id_b: str, include_history_overlap: bool, history_samples: int, x_axis: str, history_keys: list[str] | None = None,
        config_keys: list[str] | None = None, summary_keys: list[str] | None = None,
    ) -> dict:
        place = self.project(entity_name, project_name)
        pair = {"run_a": self.run(place, run_id_a), "run_b": self.run(place, run_id_b)}
        selected, answer = {}, {name: {"id": run["id"], "name": run["display_name"], "state": run["state"]} for name, run in pair.items()}
        for source, keys in (("config", config_keys), ("summary", summary_keys)):
            self.few(f"{source}_keys", keys)
            of = self.fields(place, source)
            selected[source] = keys or [path for path in of if (source == "config" or of[path] == "number") and any(reach(run[source], path)[0] for run in pair.values())]
            answer[f"{source}_diff"] = self.differences(selected[source], *(run[source] for run in pair.values()))
        answer |= {
            "metadata_diff": {name: {"created_at": run["created_at"], "heartbeat_at": run["heartbeat_at"], "tags": run.get("tags", []), "group": run.get("group")} for name, run in pair.items()},
            "selection": {"source": "explicit" if config_keys and summary_keys else "project_field_index", "config_keys": selected["config"], "summary_keys": selected["summary"]},
        }
        if include_history_overlap:
            keys = history_keys or selected["summary"][:KEYS]
            both = {name: self.get_run_history_tool(entity_name, project_name, run["id"], history_samples, x_axis, "default", keys) for name, run in pair.items()}
            answer["history_comparison"] = {
                "keys": keys, "x_axis": x_axis, "requested_samples_per_run": history_samples, **{f"{name}_rows": history["matching_rows"] for name, history in both.items()},
                "sampled": any(history["sampled"] for history in both.values()), **{f"{name}_sample": history["rows"] for name, history in both.items()},
            }
        return answer

    @staticmethod
    def differences(keys: list[str], a: dict, b: dict) -> dict:
        found: dict[str, Any] = {"only_in_run_a": {}, "only_in_run_b": {}, "changed": {}, "identical_count": 0, "in_neither_run": []}
        for key in dict.fromkeys(keys):
            (in_a, of_a), (in_b, of_b) = reach(a, key), reach(b, key)
            if not in_a and not in_b:
                found["in_neither_run"].append(key)
            elif not (in_a and in_b):
                found["only_in_run_a" if in_a else "only_in_run_b"][key] = of_a if in_a else of_b
            elif kind(of_a) == kind(of_b) and of_a == of_b:
                found["identical_count"] += 1
            else:
                delta = {"delta": float(f"{of_b - of_a:.6g}")} if kind(of_a) == kind(of_b) == "number" else {}
                found["changed"][key] = {"run_a": of_a, "run_b": of_b} | delta
        return found

    # Reports.

    def create_wandb_report_tool(self, entity_name: str, project_name: str, title: str, markdown_report_text: str = "", description: str | None = None, plots_html: Any = None, panels: list | None = None) -> str:
        place = self.project(entity_name, project_name)
        if plots_html or panels:
            raise wrong("Charts are not supported: leave panels and plots_html out, and put the numbers into markdown_report_text, as a table", "panels" if panels else "plots_html")
        if entity_name not in self.own and self.projects[place]["visibility"] != "open":
            raise wrong(f"Only members of {entity_name} can create reports in {entity_name}/{project_name}", "entity_name", "permission_denied")
        if "/" in title or len(title.splitlines()) != 1 or not re.search(r"[^\W_\u115f\u1160\u3164\uffa0]", title):
            raise wrong('title must be one line with a letter or a digit and no "/" (it breaks the report URL); use " - " or ":"', "title")
        reports, about = self.projects[place].setdefault("reports", []), {"description": description} if description and description.strip() else {}
        taken, key = {report["id"] for report in reports}, None
        while key is None or key in taken:
            key = base64.b64encode(f"View:{self.new_number()}".encode()).decode().rstrip("=")
        reports.insert(0, {"id": key, "title": title.strip(), "username": self.state["user"]["username"], "created_at": self.now.strftime("%Y-%m-%dT%H:%M:%SZ"), "text": markdown_report_text, **about})
        return f"The report was saved here: {self.reported(place, reports[0], set())['url']}"
