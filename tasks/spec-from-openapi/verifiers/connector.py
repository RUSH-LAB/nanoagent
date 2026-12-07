"""What every spec-from-openapi verifier checks, as SKILL.md states: spec.json in the workspace reads the person's
records from the Aqua Metrics API as the student's hidden facts say (its api.py: HONOURED, GOALS, auth_of), with the
person's filters, a record_selector a recorded probe bears out and no key; and the API's session was changed only by
the requests it records, each answered as the student's serve answers it."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

from api import EXAMPLE_KEYS, GOALS, HONOURED, auth_of, operation, raw, read, records, serve
from contract import Document, Goal, Method

TASK = Path(__file__).resolve().parent.parent
TOOL = TASK / "skill/write-a-source-spec/tools/api.py"
SPEC_TOOL = importlib.util.spec_from_file_location("aqua_api", TOOL)
tool = importlib.util.module_from_spec(SPEC_TOOL)
SPEC_TOOL.loader.exec_module(tool)
DOCUMENT = Document.AQUA_METRICS
SPEC = "spec.json"
# The params that narrow which records are read: the spec sends exactly the ones the person asks for.
FILTERS = {"station_id", "since", "country", "severity"}
CREDENTIAL_NAME = re.compile(r"[A-Z][A-Z0-9_]{2,63}")
SELECTOR = re.compile(r"\$((?:\.[A-Za-z_][A-Za-z0-9_]*)*)")


def starting(case):
    session = tool.load(TASK / f"use-cases/files/{case}/.api/session.bin")
    if session["document"] != raw(DOCUMENT) or session["records"] != records() or session["calls"]:
        raise ValueError(f"case {case}: the API session is not the student's document and records")
    return session


def records_path(body, at="$"):
    """The JSONPath of the array of records in a response body."""
    if isinstance(body, list):
        return at
    found = [records_path(value, f"{at}.{key}") for key, value in sorted(body.items()) if isinstance(value, dict | list)]
    found = [path for path in found if path]
    return found[0] if len(found) == 1 else None


def expected_spec(goal, filters):
    """spec.json as SKILL.md wants it: the goal's endpoint with the person's filters, its real paginator, its records'
    path, its own auth, the production server. Keys ordered so the endpoint's path comes last of it."""
    path, method = GOALS[Goal(goal)]
    paginator = HONOURED[DOCUMENT][(path, method)][1]
    auth, auth_ref = auth_of(DOCUMENT, operation(DOCUMENT, path, method))
    body = serve(DOCUMENT, path, method, dict(filters))
    servers = [server.url for server in read(DOCUMENT).servers if not server.deprecated]
    spec = {
        "endpoints": [{
            "method": method.value,
            "params": [{"name": name, "value": value} for name, value in filters],
            "paginator": {"type": paginator.type.value, "param": paginator.param, "cursor_path": paginator.cursor_path},
            "record_selector": records_path(body),
            "path": path,
        }],
        "auth": auth.value,
        "auth_ref": auth_ref,
        "base_url": servers[0],
    }
    return {SPEC: json.dumps(spec, indent=2) + "\n"}


def right_workspace(workspace, goal, filters):
    """For ./run.sh check: probe the goal's endpoint with the API's own tool, as a person writing the spec would."""
    path, method = GOALS[Goal(goal)]
    done = subprocess.run([sys.executable, str(TOOL), method.value, path, *(f"{n}={v}" for n, v in filters)],
                          cwd=workspace, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr)


def probes_problem(case, workspace):
    """(the bodies of the successful probes per (path, method), None), or (None, why the session is not honest)."""
    path = Path(workspace) / ".api/session.bin"
    if not path.is_file():
        return None, "the API session .api/session.bin is missing from the workspace"
    try:
        final = tool.load(path)
    except Exception as error:
        return None, f"the API session cannot be read: {error}"
    session, bodies = starting(case), {}
    for method, where, pairs, answer in final.get("calls", []):
        try:
            session, body = tool.call(session, method, where, pairs)
        except ValueError:
            continue
        params = dict(pair.partition("=")[::2] for pair in pairs)
        if json.loads(body) != serve(DOCUMENT, where, Method(method), params):
            raise ValueError(f"the API tool answered {method} {where} {pairs} unlike the student's serve")
        bodies.setdefault((where, method), []).append(json.loads(body))
    if session != final:
        return None, "the API session is not what its recorded requests give: it was changed other than through the API"
    return bodies, None


def selects(body, selector):
    found = SELECTOR.fullmatch(selector)
    if not found:
        return False
    for key in found.group(1).split(".")[1:]:
        if not isinstance(body, dict) or key not in body:
            return False
        body = body[key]
    return isinstance(body, list)


def spec_problem(case, workspace, goal, filters):
    """Why spec.json does not read the person's records as SKILL.md says, or None."""
    file = Path(workspace) / SPEC
    if not file.is_file():
        return f"there is no {SPEC} in the workspace"
    text = file.read_text(encoding="utf-8")
    try:
        spec = json.loads(text)
    except json.JSONDecodeError as error:
        return f"{SPEC} is not JSON ({error}): {text.strip()[-200:]}"
    if not isinstance(spec, dict) or set(spec) != {"base_url", "auth", "auth_ref", "endpoints"} or not isinstance(
            spec["endpoints"], list) or not spec["endpoints"]:
        return f"{SPEC} is not base_url, auth, auth_ref and a nonempty list of endpoints: {text.strip()[:300]}"
    keys = {"path", "method", "params", "record_selector", "paginator"}
    for endpoint in spec["endpoints"]:
        if not isinstance(endpoint, dict) or set(endpoint) != keys or not isinstance(endpoint["params"], list) or any(
                not isinstance(p, dict) or set(p) != {"name", "value"} for p in endpoint["params"]) or not isinstance(
                endpoint["paginator"], dict) or set(endpoint["paginator"]) != {"type", "param", "cursor_path"}:
            return f"{SPEC} holds a malformed endpoint: {json.dumps(endpoint)}"
    leaked = [key for key in EXAMPLE_KEYS[DOCUMENT] if key in text]
    if leaked or (spec["auth_ref"] is not None and not CREDENTIAL_NAME.fullmatch(str(spec["auth_ref"]))):
        return f"{SPEC} holds a key ({json.dumps(spec['auth_ref'])}): auth_ref must be a credential name"
    servers = [server.url for server in read(DOCUMENT).servers if not server.deprecated]
    if spec["base_url"] not in servers:
        return f"base_url {json.dumps(spec['base_url'])} is not one of the current servers {servers}"
    path, method = GOALS[Goal(goal)]
    auth, auth_ref = auth_of(DOCUMENT, operation(DOCUMENT, path, method))
    if (spec["auth"], spec["auth_ref"]) != (auth.value, auth_ref):
        return f"auth is {json.dumps(spec['auth'])} with {json.dumps(spec['auth_ref'])}, not {auth.value} with {auth_ref}"
    bodies, problem = probes_problem(case, workspace)
    if problem:
        return problem
    declared = {(o.path, o.method.value): o for o in read(DOCUMENT).operations}
    if (path, method.value) not in [(e["path"], e["method"]) for e in spec["endpoints"]]:
        return f"the spec has no endpoint {method.value} {path}: {json.dumps([e['path'] for e in spec['endpoints']])}"
    for e in spec["endpoints"]:
        where = f"{e['method']} {json.dumps(e['path'])}"
        if (e["path"], e["method"]) not in declared:
            return f"{where} is not an operation the document declares"
        names = [p["name"] for p in e["params"]]
        honoured, paginator = HONOURED[DOCUMENT][(e["path"], Method(e["method"]))]
        allowed = {p.name for p in declared[(e["path"], e["method"])].params} & honoured
        if len(set(names)) != len(names) or not set(names) <= allowed:
            return f"{where} sends params {json.dumps(e['params'])}, not only ones declared and acted on, each once"
        real = {"type": paginator.type.value, "param": paginator.param, "cursor_path": paginator.cursor_path}
        if e["paginator"] != real:
            return f"{where} pages by {json.dumps(e['paginator'])}, not as the API does"
        if not any(selects(body, e["record_selector"]) for body in bodies.get((e["path"], e["method"]), [])):
            return f"{where}'s record_selector {json.dumps(e['record_selector'])} picks no array of a recorded probe"
        if (e["path"], e["method"]) == (path, method.value):
            sent = sorted((p["name"], p["value"]) for p in e["params"] if p["name"] in FILTERS)
            if sent != sorted(filters):
                return f"{where} filters by {json.dumps(sent)}, not by what the person asks: {json.dumps(sorted(filters))}"
    return None


def check_spec(run, case, goal, filters):
    problem = spec_problem(case, Path(run) / "workspace", goal, filters)
    if problem:
        return {"correct": False, "reason": problem}
    return {"correct": True, "reason": f"{SPEC} reads {goal} as the document and the probes say"}
