"""A pytest plugin that records every test's outcome in a JSON file.

Loaded with ``-p nanoagent_pytest_json`` (the module is copied into the instance's virtual
environment at set-up). It writes ``{"outcomes": {node id: outcome}, "crash": {node id: exception
type}, "collection_errors": [node ids], "exit_status": int}`` to the file named by
``NANOAGENT_PYTEST_JSON`` when the session ends. Outcomes are ``passed``, ``failed``, ``error`` (a
failing setup or teardown), ``skipped``, ``xfailed`` and ``xpassed``; a module that fails to import
is a collection error. With ``NANOAGENT_REVERSE=1`` the collected tests run in reverse order.

Pure standard library, so it runs under every pytest from 4.5 on.
"""

import json
import os

ENV = "NANOAGENT_PYTEST_JSON"
REVERSE = "NANOAGENT_REVERSE"
OUTCOMES = {}
CRASH = {}
TYPES = {}
COLLECTION_ERRORS = []


def pytest_collection_modifyitems(session, config, items):
    if os.environ.get(REVERSE) == "1":
        items.reverse()


def pytest_runtest_makereport(item, call):
    # Not a wrapper and returns None: pytest's own implementation still makes the report.
    excinfo = getattr(call, "excinfo", None)
    if excinfo is not None:
        try:
            TYPES[(item.nodeid, call.when)] = excinfo.typename
        except Exception:  # noqa: BLE001 - a crash type is a detail, never a reason to fail the run
            TYPES[(item.nodeid, call.when)] = ""


def failed(report):
    OUTCOMES[report.nodeid] = "error" if report.when != "call" else "failed"
    CRASH.setdefault(report.nodeid, TYPES.get((report.nodeid, report.when), ""))


def pytest_runtest_logreport(report):
    nodeid = report.nodeid
    xfail = hasattr(report, "wasxfail")
    if report.when == "setup":
        if report.failed:
            failed(report)
        elif report.skipped:
            OUTCOMES[nodeid] = "xfailed" if xfail else "skipped"
        return
    if report.when == "call":
        if xfail:
            OUTCOMES[nodeid] = "xfailed" if report.skipped else "xpassed" if report.passed else "failed"
        elif report.failed:
            failed(report)
        else:
            OUTCOMES[nodeid] = report.outcome
        return
    if report.when == "teardown" and report.failed and OUTCOMES.get(nodeid) == "passed":
        failed(report)


def pytest_collectreport(report):
    if report.failed:
        COLLECTION_ERRORS.append(report.nodeid)


def pytest_sessionfinish(session, exitstatus):
    path = os.environ.get(ENV)
    if not path:
        return
    record = {
        "outcomes": OUTCOMES,
        "crash": {nodeid: kind for nodeid, kind in CRASH.items() if OUTCOMES.get(nodeid) in ("failed", "error")},
        "collection_errors": COLLECTION_ERRORS,
        "exit_status": int(exitstatus),
    }
    with open(path, "w", encoding="utf-8") as stream:
        json.dump(record, stream, indent=1, sort_keys=True)
