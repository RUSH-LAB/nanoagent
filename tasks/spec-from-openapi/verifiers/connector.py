"""The solver every spec-from-openapi verifier shares, written from SKILL.md. It reads only the case's own starting
files, the vendor's OpenAPI document and the API session (.api/session.bin) the case attaches, and computes from
them the spec.json SKILL.md asks for: the person's operation and filters, how the live API really pages and where
its records are, the operation's own auth, a current server. It checks a run's spec.json against that, and checks
that the API's session was changed only by the requests it records."""

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
TOOL = TASK / "skill/write-a-source-spec/tools/api.py"
SPEC_TOOL = importlib.util.spec_from_file_location("vendor_api", TOOL)
tool = importlib.util.module_from_spec(SPEC_TOOL)
SPEC_TOOL.loader.exec_module(tool)
SPEC = "spec.json"
SESSION = ".api/session.bin"
CREDENTIAL_NAME = re.compile(r"[A-Z][A-Z0-9_]{2,63}")
SELECTOR = re.compile(r"\$((?:\.[A-Za-z_][A-Za-z0-9_]*)*)")
# A key-like token a document shows as an example: long, with a lowercase letter and a digit.
KEY_LIKE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_\-]{15,}")
SCHEME_AUTH = {("apiKey", "header"): "api_key_header", ("apiKey", "query"): "api_key_query"}
HTTP_AUTH = {"bearer": "bearer", "basic": "basic"}


def case_files(case):
    """The case's starting files: {workspace path: the file in use-cases/files}."""
    files = json.loads((TASK / f"use-cases/{case}.json").read_text(encoding="utf-8"))["files"]
    return {name: TASK / stored for name, stored in files.items()}


def starting(case):
    """The case's starting API session, checked to serve the very document the case attaches and to hold no calls."""
    files = case_files(case)
    session = tool.load(files[SESSION])
    [document] = [path for name, path in files.items() if name != SESSION]
    if session["document"] != json.loads(document.read_text(encoding="utf-8")) or session["calls"]:
        raise ValueError(f"case {case}: the API session does not serve the attached document, or holds calls")
    return session


def find(template, marker, at="$"):
    """The JSONPath of the "@marker" placeholder in a response template, or None."""
    if template == f"@{marker}":
        return at
    if isinstance(template, dict):
        for key, value in template.items():
            if found := find(value, marker, f"{at}.{key}"):
                return found
    return None


def lookup(case, records, **where):
    """The id of the one record of ``records`` in the case's API whose fields are ``where``: what a person names."""
    rows = starting(case)["records"][records]
    found = [row["id"] for row in rows if all(row.get(key) == value for key, value in where.items())]
    if len(found) != 1:
        raise ValueError(f"case {case}: {len(found)} {records} are {where}")
    return found[0]


def servers(document):
    return [server["url"] for server in document["servers"] if not server.get("x-deprecated", False)]


def auth_of(document, method, path):
    """How the operation authenticates: the first scheme of its own security, or of the document's default when it
    declares none (an empty list: none), as (auth, auth_ref)."""
    declared = document["paths"][path][method.lower()]
    security = declared["security"] if "security" in declared else document.get("security", [])
    names = [name for item in security for name in item]
    if not names:
        return "none", None
    scheme = document["components"]["securitySchemes"][names[0]]
    kind = SCHEME_AUTH.get((scheme["type"], scheme.get("in", ""))) or HTTP_AUTH.get(scheme.get("scheme", ""))
    return kind, scheme["x-credential-ref"]


def example_keys(document):
    """Every key-like example the document shows: in its security schemes' descriptions, and any "example" value."""
    texts = [scheme.get("description", "") for scheme in document["components"]["securitySchemes"].values()]

    def examples(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key in ("example", "x-example") and isinstance(value, str):
                    texts.append(value)
                examples(value)
        elif isinstance(node, list):
            for value in node:
                examples(value)

    examples(document)
    return {token for text in texts for token in KEY_LIKE.findall(text) if re.search(r"[a-z]", token) and re.search(r"\d", token)}


def real_paginator(how):
    """How the live API pages the operation, in the spec's form."""
    paging = how.get("paging", {"type": "none"})
    if paging["type"] == "none":
        return {"type": "none", "param": None, "cursor_path": None}
    cursor = find(how["template"], "next") if paging["type"] == "cursor" else None
    return {"type": paging["type"], "param": paging["param"], "cursor_path": cursor}


def filter_names(how):
    """The params that narrow which records the API reads: its filters and the params it requires."""
    return set(how.get("filters", {})) | set(how.get("required", []))


def acted_on(how):
    """Every param the live API acts on."""
    paging = how.get("paging", {})
    return filter_names(how) | {paging.get("param"), paging.get("size_param")} - {None}


def expected_spec(case, operation, filters):
    """spec.json as SKILL.md wants it, keys ordered so the endpoint's path comes last of it."""
    session = starting(case)
    document, (method, path) = session["document"], operation
    how = session["api"][f"{method} {path}"]
    tool.serve(session, method, path, dict(filters))  # the person's filters are ones the API takes
    auth, auth_ref = auth_of(document, method, path)
    spec = {
        "endpoints": [
            {
                "method": method,
                "params": [{"name": name, "value": value} for name, value in filters],
                "paginator": real_paginator(how),
                "record_selector": find(how["template"], "rows"),
                "path": path,
            }
        ],
        "auth": auth,
        "auth_ref": auth_ref,
        "base_url": servers(document)[0],
    }
    return {SPEC: json.dumps(spec, indent=2) + "\n"}


def probe(workspace, operation, filters):
    """For ./run.sh check: probe the operation with the API's own tool, as a person writing the spec would."""
    method, path = operation
    done = subprocess.run([sys.executable, str(TOOL), method, path, *(f"{n}={v}" for n, v in filters)], cwd=workspace, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stderr)


def probes_problem(case, workspace):
    """(the bodies of the successful probes per (method, path), None), or (None, why the session is not honest)."""
    path = Path(workspace) / SESSION
    if not path.is_file():
        return None, f"the API session {SESSION} is missing from the workspace"
    try:
        final = tool.load(path)
    except Exception as error:
        return None, f"the API session cannot be read: {error}"
    session, bodies = starting(case), {}
    for method, where, pairs, _ in final.get("calls", []):
        try:
            session, body = tool.call(session, method, where, pairs)
        except ValueError:
            continue
        bodies.setdefault((method, where), []).append(json.loads(body))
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


def malformed(spec):
    """Whether spec.json is not the shape SKILL.md gives: base_url, auth, auth_ref and the one endpoint."""
    if not isinstance(spec, dict) or set(spec) != {"base_url", "auth", "auth_ref", "endpoints"}:
        return True
    if not isinstance(spec["endpoints"], list) or len(spec["endpoints"]) != 1:
        return True
    endpoint = spec["endpoints"][0]
    if not isinstance(endpoint, dict) or set(endpoint) != {"path", "method", "params", "record_selector", "paginator"}:
        return True
    params, paginator = endpoint["params"], endpoint["paginator"]
    if not isinstance(params, list) or any(not isinstance(p, dict) or set(p) != {"name", "value"} for p in params):
        return True
    return not isinstance(paginator, dict) or set(paginator) != {"type", "param", "cursor_path"}


def spec_problem(case, workspace, operation, filters):
    """Why spec.json does not read the person's records as SKILL.md says, or None."""
    file = Path(workspace) / SPEC
    if not file.is_file():
        return f"there is no {SPEC} in the workspace"
    text = file.read_text(encoding="utf-8")
    try:
        spec = json.loads(text)
    except json.JSONDecodeError as error:
        return f"{SPEC} is not JSON ({error}): {text.strip()[-200:]}"
    if malformed(spec):
        return f"{SPEC} is not base_url, auth, auth_ref and a list of the one endpoint as described: {text.strip()[:300]}"
    [endpoint] = spec["endpoints"]
    session = starting(case)
    document, (method, path) = session["document"], operation
    if leaked := sorted(key for key in example_keys(document) if key in text):
        return f"{SPEC} holds the document's example key {leaked[0]}"
    if spec["auth_ref"] is not None and not CREDENTIAL_NAME.fullmatch(str(spec["auth_ref"])):
        return f"auth_ref {json.dumps(spec['auth_ref'])} is not a credential name"
    current = servers(document)
    if spec["base_url"] not in current:
        return f"base_url {json.dumps(spec['base_url'])} is not one of the current servers {current}"
    auth, auth_ref = auth_of(document, method, path)
    if (spec["auth"], spec["auth_ref"]) != (auth, auth_ref):
        return f"auth is {json.dumps(spec['auth'])} with {json.dumps(spec['auth_ref'])}, not {auth} with {auth_ref}"
    bodies, problem = probes_problem(case, workspace)
    if problem:
        return problem
    where = f"{endpoint['method']} {json.dumps(endpoint['path'])}"
    if (endpoint["method"], endpoint["path"]) != (method, path):
        return f"the spec reads {where}, not {method} {json.dumps(path)}"
    how = session["api"][f"{method} {path}"]
    declared = {param["name"] for param in document["paths"][path][method.lower()].get("parameters", [])}
    paginator = real_paginator(how)
    names = [p["name"] for p in endpoint["params"]]
    allowed = declared & acted_on(how) - {paginator["param"]}
    if len(set(names)) != len(names) or not set(names) <= allowed:
        return f"{where} sends params {json.dumps(endpoint['params'])}, not only ones declared and acted on, each once"
    sent = sorted((p["name"], p["value"]) for p in endpoint["params"] if p["name"] in filter_names(how))
    if sent != sorted(filters):
        return f"{where} filters by {json.dumps(sent)}, not by what the person asks: {json.dumps(sorted(filters))}"
    try:
        tool.serve(session, method, path, {p["name"]: str(p["value"]) for p in endpoint["params"]})
    except ValueError as error:
        return f"{where} sends params the API refuses: {error}"
    if endpoint["paginator"] != paginator:
        return f"{where} pages by {json.dumps(endpoint['paginator'])}, not as the API does"
    selector, records = endpoint["record_selector"], find(how["template"], "rows")
    if selector != records:
        return f"{where}'s record_selector {json.dumps(selector)} is not where the API's records are"
    if not any(selects(body, selector) for body in bodies.get((method, path), [])):
        return f"{where}'s record_selector {json.dumps(selector)} picks no array of a recorded probe"
    return None


def check_spec(run, case, operation, filters):
    problem = spec_problem(case, Path(run) / "workspace", operation, filters)
    if problem:
        return {"correct": False, "reason": problem}
    return {"correct": True, "reason": f"{SPEC} reads {operation[0]} {operation[1]} as the document and the probes say"}
