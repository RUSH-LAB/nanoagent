"""Writes tonylexfi-drift-plan's five cases (batch files, bq schemas, use cases, verifiers) and prints each answer
next to what its plausible misreadings give. Run from the repo root."""

import json
import sys
from decimal import Decimal
from pathlib import Path

TASK = Path("tasks/tonylexfi-drift-plan")
sys.path.insert(0, str(TASK / "verifiers"))
import drift  # noqa: E402
from drift import answer, profile, schema_file, stated  # noqa: E402


def bq(*fields):
    """bq show --schema --format=prettyjson output; a field given without a mode leaves it out, as bq does."""
    return json.dumps([{"name": n, "type": t, **({"mode": m} if m else {})} for n, t, m in fields], indent=2) + "\n"


# Batches are written as the exporter writes them: one JSON object per line, floats as raw text.
CASES = {
    "001": dict(
        what="the standard case: a widened integer, a mixed string, an active flag missing from one record",
        stated=[("id", "integer", False), ("load", "integer", True), ("region", "string", True),
                ("active", "boolean", False), ("notes", "string", True), ("site_code", "string", False)],
        batch=("meter-batch-0412.jsonl", [
            '{"id": 4101, "load": 17, "region": "north", "active": true, "new_metric": 0.82}',
            '{"id": 4102, "load": 22.5, "region": "north", "active": false, "new_metric": 1.07}',
            '{"id": 4103, "load": null, "region": 7, "new_metric": 0.91}',
            '{"id": 4104, "load": 19, "region": "south", "active": true, "new_metric": 1.2}']),
        prompt="Our meter_readings table has id as a required integer, load as a nullable integer, region as a "
               "nullable string, active as a required boolean, notes as a nullable string and site_code as a "
               "required string. The vendor sent a new batch, it's attached. Before I load it, what should happen "
               "to each field?"),
    "002": dict(
        what="a field bq lists without a mode is nullable, a NUMERIC field takes whole amounts",
        schema=("orders_schema.json", bq(("order_id", "INTEGER", "REQUIRED"), ("customer_id", "INTEGER", "REQUIRED"),
                                         ("amount", "NUMERIC", "REQUIRED"), ("coupon_code", "STRING", None),
                                         ("gift", "BOOLEAN", "NULLABLE"))),
        batch=("orders-20261130.jsonl", [
            '{"order_id": 880211, "customer_id": 5512, "amount": 49.99, "gift": false, "discount": 5, "channel_ref": null}',
            '{"order_id": 880212, "customer_id": 6120, "amount": 25, "gift": true, "discount": 2.5, "channel_ref": null}',
            '{"order_id": 880213, "customer_id": 5512, "amount": 112.4, "gift": false, "discount": 0, "channel_ref": null}']),
        prompt="Last night's orders export is attached, along with the table schema I pulled with bq show. Can you "
               "go field by field and tell me what the migration should do before we load it?"),
    "003": dict(
        what="a whole number written as 12.0 is a number, so the integer column widens; an all-null nullable column "
             "is compatible",
        schema=("events_schema.json", bq(("user_id", "INTEGER", "REQUIRED"), ("event_name", "STRING", "REQUIRED"),
                                         ("session_length", "INTEGER", "NULLABLE"), ("score", "FLOAT64", "NULLABLE"),
                                         ("country", "STRING", "NULLABLE"))),
        batch=("events-2026-12-02.jsonl", [
            '{"user_id": 301, "event_name": "page_view", "session_length": 340, "score": 3, "country": null}',
            '{"user_id": 302, "event_name": "signup", "session_length": 12.0, "score": 4, "country": null}',
            '{"user_id": 303, "event_name": "page_view", "session_length": 95, "score": 5, "country": null}',
            '{"user_id": 301, "event_name": "purchase", "session_length": 410, "score": 2, "country": null}']),
        prompt="the events feed changed again. schema for the events table and today's file are attached, what do "
               "we do with each column?"),
    "004": dict(
        what="0 and 1 are not booleans and true is not an integer; a new field mixing text and numbers conflicts",
        stated=[("is_member", "boolean", True), ("visits", "integer", True), ("plan", "string", False),
                ("joined_year", "integer", True)],
        batch=("members_export.jsonl", [
            '{"member": "A-1001", "is_member": 1, "visits": 14, "plan": "monthly", "promo": "SPRING", "rating": 4}',
            '{"member": "A-1002", "is_member": 0, "visits": true, "plan": "annual", "promo": 10, "rating": 4.5}',
            '{"member": "A-1003", "is_member": 1, "visits": 3, "plan": "monthly", "promo": null, "rating": 5}']),
        prompt="Hi! I'm helping our gym switch membership software and the new system's first export is attached. "
               "Our members table has is_member (true or false), visits (a whole number), plan (text, always filled "
               "in) and joined_year (a whole number). Only plan is required, the rest can be empty. What should we "
               "do with each field when we bring the export in?"),
    "005": dict(
        what="nulls in a required column win over its type conflict, and a missing key is a null",
        schema=("ledger_schema.json", bq(("txn_id", "STRING", "REQUIRED"), ("account", "INTEGER", "REQUIRED"),
                                         ("amount", "FLOAT64", "REQUIRED"), ("memo", "STRING", "NULLABLE"),
                                         ("posted", "BOOLEAN", "REQUIRED"))),
        batch=("bank-feed-1201.jsonl", [
            '{"txn_id": "T-90311", "account": 40211, "amount": -82.15, "posted": true, "branch": "Elm St"}',
            '{"txn_id": "T-90312", "account": "00412", "amount": 1500.0, "posted": true, "branch": "Elm St"}',
            '{"txn_id": "T-90313", "account": null, "amount": -12.5, "posted": false, "branch": "Harbor"}',
            '{"txn_id": "T-90314", "account": 40211, "posted": true, "branch": "Harbor"}']),
        prompt="Can you look at this before the 6am load? Forwarding from Priya.\n\n---------- Forwarded message "
               "----------\nFrom: Priya Nair\nSubject: bank feed\n\nThe bank's transaction feed for Dec 1 is "
               "attached, plus the ledger table's schema. Something looks off with the account numbers. What should "
               "happen to each field?"),
}

VERIFIER = '''"""Use case {case} of tonylexfi-drift-plan: {what}."""

from drift import answer, check_answer, profile, {baseline_fn}

{baseline_comment}
BASELINE = {baseline}
EXPECTED = answer(BASELINE, profile("{case}", "{batch}"))


def check(run):
    return check_answer(run, EXPECTED)
'''


def misread(case, spec, how):
    """The answer under one plausible misreading."""
    baseline = stated(spec["stated"]) if "stated" in spec else schema_file(case, spec["schema"][0])
    if how == "mode missing = required" and "schema" in spec:
        raw = {f["name"]: f for f in json.loads((drift.FILES / case / spec["schema"][0]).read_text())}
        for field in baseline:
            if "mode" not in raw[field.name]:
                field.nullable = False
    saved = drift.kind_of
    if how == "12.0 as integer":
        drift.kind_of = lambda v: drift.DataType.INTEGER if isinstance(v, Decimal) and v == v.to_integral() else saved(v)
    if how == "bool as integer":
        drift.kind_of = lambda v: drift.DataType.INTEGER if isinstance(v, bool) else saved(v)
    observed = profile(case, spec["batch"][0])
    drift.kind_of = saved
    if how == "missing key not null":
        records = [json.loads(line) for line in spec["batch"][1]]
        for field in observed:
            field.null_count = sum(field.name in r and r[field.name] is None for r in records)
    if how == "type before nulls":
        for field in observed:
            base = next((b for b in baseline if b.name == field.name), None)
            kinds = {k.value for k in field.types}
            if base and not base.nullable and field.null_count and not kinds <= {base.type.value} | (
                    {"integer"} if base.type.value == "number" else set()):
                field.null_count = 0
    return answer(baseline, observed)


for case, spec in CASES.items():
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    name, lines = spec["batch"]
    (folder / name).write_text("\n".join(lines) + "\n", encoding="utf-8")
    files = {name: f"use-cases/files/{case}/{name}"}
    if "schema" in spec:
        (folder / spec["schema"][0]).write_text(spec["schema"][1], encoding="utf-8")
        files[spec["schema"][0]] = f"use-cases/files/{case}/{spec['schema'][0]}"
        baseline_fn, comment = "schema_file", "# The table's schema, the bq show file the prompt attaches."
        baseline = f'schema_file("{case}", "{spec["schema"][0]}")'
    else:
        baseline_fn, comment = "stated", "# The table's fields as the prompt states them: (name, type, nullable)."
        baseline = "stated(" + json.dumps(spec["stated"]).replace("false", "False").replace("true", "True") + ")"
    body = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(
        case=case, what=spec["what"], baseline_fn=baseline_fn, baseline_comment=comment, baseline=baseline,
        batch=name), encoding="utf-8")
    right = misread(case, spec, None)
    print(case, right)
    for how in ("mode missing = required", "12.0 as integer", "bool as integer", "missing key not null",
                "type before nulls"):
        wrong = misread(case, spec, how)
        if wrong != right:
            print("   ", how, "->", [w for w, r in zip(wrong, right) if w != r])
