"""Writes spec-from-openapi's five cases (the vendor's OpenAPI document, and the API's hidden session for the skill's
tools/api.py), the verifiers, and checks that every plausible mistake in a spec is rejected in some case:
python3 gen.py <repo>"""

import json
import shutil
import sys
import tempfile
import zlib
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/spec-from-openapi"
sys.path.insert(0, str(TASK / "verifiers"))
import connector  # noqa: E402

DOC = "aqua-metrics-openapi.json"
# Each case: the goal, the filters the person asks for, the prompt.
CASES = {
    "001": ("alerts", [],
            "We're adding Aqua Metrics to our ingestion platform. Can you write the source spec for their alerts? The "
            "vendor's OpenAPI document is attached, and you can hit their API to check how it actually behaves."),
    "002": ("observations", [("station_id", "ST-002")],
            "I need a source spec that pulls the water-quality observations for station ST-002 from the Aqua Metrics "
            "API. Their OpenAPI doc is attached, but I don't fully trust it, so check it against the API."),
    "003": ("stations", [("country", "NO")],
            "Write me a source spec for the Aqua Metrics monitoring stations in Norway only (country code NO). The "
            "OpenAPI document is attached."),
    "004": ("regions", [],
            "Can you put together the source spec for the Aqua Metrics regions list? The OpenAPI file is in the "
            "folder."),
    "005": ("alerts", [("severity", "high")],
            "We only want the high severity alerts from Aqua Metrics in the warehouse. Could you write the source "
            "spec for that? Their OpenAPI document is attached."),
}

VERIFIER = '''"""Use case {n} of spec-from-openapi: a source spec for {goal}{filtered}."""

from connector import check_spec, expected_spec
from connector import right_workspace as probe

# The records the person wants, and the filters they ask for.
GOAL, FILTERS = "{goal}", {filters!r}
EXPECTED = expected_spec(GOAL, FILTERS)


def right_workspace(workspace, expected):
    probe(workspace, GOAL, FILTERS)


def check(run):
    return check_spec(run, "{n}", GOAL, FILTERS)
'''

document = json.loads((TASK / "verifiers/fixtures/aqua-metrics.json").read_text(encoding="utf-8"))
data = json.loads((TASK / "verifiers/fixtures/records.json").read_text(encoding="utf-8"))
for n, (goal, filters, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / n
    (folder / ".api").mkdir(parents=True, exist_ok=True)
    session = {"document": document, "records": data, "calls": []}
    (folder / ".api/session.bin").write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))
    (folder / DOC).write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    filtered = "".join(f", {name} {value}" for name, value in filters)
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, goal=goal, filtered=filtered, filters=filters))
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
            "files": {DOC: f"use-cases/files/{n}/{DOC}", ".api/session.bin": f"use-cases/files/{n}/.api/session.bin"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n")


def judged(n, spec, probe=True):
    goal, filters, _ = CASES[n]
    with tempfile.TemporaryDirectory() as folder:
        workspace = Path(folder)
        shutil.copytree(TASK / "use-cases/files" / n / ".api", workspace / ".api")
        if probe:
            connector.right_workspace(workspace, goal, filters)
        (workspace / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
        return connector.spec_problem(n, workspace, goal, filters)


def bent(n, change):
    spec = json.loads(connector.expected_spec(*CASES[n][:2])["spec.json"])
    endpoint = spec["endpoints"][0]
    if change(spec, endpoint) is False:
        return None
    return spec


MISTAKES = {
    "the deprecated server": lambda s, e: s.update(base_url="https://v0.aquametrics.example"),
    "the document's default auth for every endpoint": lambda s, e: s.update(auth="api_key_header",
                                                                          auth_ref="AQUA_METRICS_API_KEY"),
    "the example key as auth_ref": lambda s, e: s.update(auth_ref="amk_live_4f9c2e7a1b8d3c6e5f0a"),
    "the declared page param taken for the paging": lambda s, e: e.update(
        paginator={"type": "page", "param": "page", "cursor_path": None}) if e["path"] == "/v1/alerts" else False,
    "no paging where the document declares none": lambda s, e: e.update(
        paginator={"type": "none", "param": None, "cursor_path": None}) if e["path"] == "/v1/observations" else False,
    "the declared limit sent though ignored": lambda s, e: e["params"].append(
        {"name": "limit", "value": "100"}) if e["path"] == "/v1/observations" else False,
    "the response object taken for the records": lambda s, e: e.update(
        record_selector="$" if e["record_selector"] != "$" else "$.items"),
    "the outer object of nested records": lambda s, e: e.update(
        record_selector="$.data") if e["record_selector"] == "$.data.items" else False,
    "the person's filter left out": lambda s, e: e.update(params=[]) if e["params"] else False,
}
bad = False
for n in CASES:
    right = json.loads(connector.expected_spec(*CASES[n][:2])["spec.json"])
    assert judged(n, right) is None, (n, judged(n, right))
    print(n, json.dumps(right))
caught = {mistake: [n for n in CASES if (spec := bent(n, change)) is not None and judged(n, spec)]
          for mistake, change in MISTAKES.items()}
caught["no probe of the endpoint"] = [n for n in CASES if judged(n, json.loads(
    connector.expected_spec(*CASES[n][:2])["spec.json"]), probe=False)]
for mistake, cases in caught.items():
    print(f"{mistake:48} {' '.join(cases) or 'NONE'}")
    bad |= not cases
for cache in (TASK / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
sys.exit(1 if bad else 0)
