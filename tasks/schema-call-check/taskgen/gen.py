"""Writes schema-call-check's five cases (tools.json, calls.jsonl, use case, verifier) and checks each answer against
the student's own judge (verifier/rules.py). Case 001 is the student's first batch. Run from the repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/schema-call-check")
STUDENT = Path("submissions/schema-call-check")
sys.path[:0] = [str(TASK / "verifiers"), str(STUDENT)]
from calls import answer  # noqa: E402
from verifier.rules import judge, read_object  # noqa: E402


def obj(properties, required):
    return {"type": "object", "properties": properties, "required": required}


S, INT, N, B = ({"type": kind} for kind in ("string", "integer", "number", "boolean"))
STUDENT_TOOLS = [{"name": entry["tool"], "description": description, "parameters": entry["schema"]}
                 for entry, description in zip(json.loads((STUDENT / "src/plugin/data/schemas.json").read_text()),
                                               ["Book a meeting room.", "Log a sensor reading.", "List notes.",
                                                "Set mixer channel levels."])]
TOOLS = {
    "001": STUDENT_TOOLS,
    "002": [
        {"name": "create_ticket", "description": "Open a support ticket.", "parameters": obj(
            {"subject": S, "priority": {"type": "integer", "enum": [1, 2, 3, 4]}, "tags": {"type": "array", "items": S},
             "customer_id": S}, ["subject", "priority"])},
        {"name": "search_tickets", "description": "Search support tickets.", "parameters": obj(
            {"query": S, "max_results": INT, "include_closed": B}, ["query"])}],
    "003": [
        {"name": "create_event", "description": "Create a calendar event.", "parameters": obj(
            {"title": S, "start": S, "duration_minutes": INT, "attendees": {"type": "array", "items": S},
             "visibility": {"type": "string", "enum": ["public", "private"]}}, ["title", "start"])},
        {"name": "find_free_slot", "description": "Find a free slot on a day.", "parameters": obj(
            {"date": S, "length_minutes": INT, "working_hours_only": B}, ["date", "length_minutes"])}],
    "004": [
        {"name": "create_refund", "description": "Refund a payment, in full or in part.", "parameters": obj(
            {"payment_id": S, "amount": N,
             "reason": {"type": "string", "enum": ["duplicate", "fraudulent", "requested_by_customer"]}, "notify": B},
            ["payment_id"])},
        {"name": "list_payments", "description": "List recent payments.", "parameters": obj(
            {"limit": INT, "status": {"type": "string", "enum": ["succeeded", "pending", "failed"]},
             "customer_ids": {"type": "array", "items": S}}, [])}],
    "005": [
        {"name": "set_thermostat", "description": "Set a heating zone's target temperature.", "parameters": obj(
            {"zone": {"type": "integer", "enum": [1, 2, 3]}, "target": N,
             "mode": {"type": "string", "enum": ["heat", "cool", "auto"]}}, ["zone", "target"])},
        {"name": "set_lights", "description": "Switch lights in some rooms.", "parameters": obj(
            {"rooms": {"type": "array", "items": S}, "brightness": INT, "on": B}, ["rooms", "on"])}],
}


def student_calls(batch):
    return [(call["id"], call["tool"], call["arguments"])
            for call in json.loads((STUDENT / f"src/plugin/data/batches/{batch}.json").read_text())]


CALLS = {
    "001": student_calls("batch-1"),
    "002": [
        ("d1", "create_ticket", '{"subject": "Card charged twice", "priority": 2, "tags": ["billing"], "customer_id": "C-1093"}'),
        ("d2", "create_ticket", '{"subject": "Login loop", "priority": 1e0, "tags": ["auth", 2, false]}'),
        ("d3", "create_ticket", '{"subject": "Export broken", "priority": 5, "tags": "bug"}'),
        ("d4", "search_tickets", '{}'),
        ("d5", "search_tickets", '{"query": "refund", "max_results": -1.5e2}'),
        ("d6", "search_tickets", '{"query": "refund", "include_closed": 0, "Max_results": 10}'),
        ("d7", "create_ticket", '{"subject": "Slow dashboard", "priority": "2", "customer_id": null}'),
        ("d8", "search_tickets", '{"query": "outage", "max_results": 25, "include_closed": true}'),
    ],
    "003": [
        ("call_01", "create_event", '{"title": "Design review", "start": "2027-02-09T14:00", "duration_minutes": 45, "attendees": ["ana@acme.io", "raj@acme.io"]}'),
        ("call_02", "create_event", '{"title": "1:1", "start": "2027-02-10T09:30", "duration_minutes": 30.5}'),
        ("call_03", "create_event", '{"title": null, "start": "2027-02-10T11:00", "visibility": "Private"}'),
        ("call_04", "create_event", '{"title": "Offsite", "attendees": "team@acme.io", "visibility": 1}'),
        ("call_05", "create_event", '{"Title": "Standup", "start": "2027-02-11T09:00", "visibility": "public"}'),
        ("call_06", "find_free_slot", '{"date": "2027-02-12", "length_minutes": 60, "working_hours_only": "true"}'),
        ("call_07", "find_free_slot", '{"date": "2027-02-12", "length": 30}'),
        ("call_08", "find_free_slot", '{"date": "2027-02-13", "length_minutes": 90, "working_hours_only": false}'),
    ],
    "004": [
        ("r1", "create_refund", '{"payment_id": "pay_8812", "amount": 12, "reason": "duplicate"}'),
        ("r2", "create_refund", '{"payment_id": "pay_8813", "amount": "12.50", "notify": true}'),
        ("r3", "create_refund", '{"payment_id": "pay_8814", "reason": null, "currency": "usd"}'),
        ("r4", "create_refund", '{"amount": 30.0, "reason": "Fraudulent"}'),
        ("r5", "list_payments", '{}'),
        ("r6", "list_payments", '{"limit": 2.0e1, "status": "SUCCEEDED"}'),
        ("r7", "list_payments", '{"customer_ids": ["cus_1", null, 3], "status": "failed"}'),
        ("r8", "list_payments", '{"limit": 50, "customer_ids": "cus_9"}'),
    ],
    "005": [
        ("t1", "set_thermostat", '{"zone": 2, "target": 21}'),
        ("t2", "set_thermostat", '{"zone": "2", "target": 20.5, "mode": "Heat"}'),
        ("t3", "set_thermostat", '{"zone": 4, "target": 19.5, "mode": "cool"}'),
        ("t4", "set_thermostat", '{"zone": 1.0, "mode": "auto"}'),
        ("t5", "set_lights", '{"rooms": [], "on": false}'),
        ("t6", "set_lights", '{"rooms": ["kitchen", "hall"], "brightness": 75.0, "on": 1}'),
        ("t7", "set_lights", '{"rooms": "kitchen", "on": true, "colour": "warm"}'),
        ("t8", "set_lights", '{"brightness": 40, "on": null}'),
    ],
}
PROMPTS = {
    "001": "Our room-booking agent has been throwing errors. I exported the tool definitions to tools.json and the "
           "calls it made to calls.jsonl. Which calls don't match their schemas, and what's wrong with each?",
    "002": "Our support bot's ticket calls keep failing validation. tools.json has its function definitions and "
           "calls.jsonl the calls from this morning. Can you check every call against its schema and tell me exactly "
           "what each one gets wrong?",
    "003": "We're evaluating a calendar assistant model. tools.json has the function definitions we gave it and "
           "calls.jsonl has the calls it produced. Please go through each call and list every schema violation.",
    "004": "Before we replay these refund calls against prod I want them validated. Definitions are in tools.json, "
           "the model's calls in calls.jsonl. What's invalid?",
    "005": "Smart home voice agent, last night's logs. tools.json is what the agent had, calls.jsonl what it called. "
           "Which calls would our strict validator reject and why?",
}
WHAT = {"001": "the student's first batch.", "002": "a support bot's calls: exponents are not integers, several bad items are one wrong type.",
        "003": "a calendar assistant's calls: a required parameter given as null is the wrong type, not missing.",
        "004": "refund calls: 2.0e1 is not an integer, several bad items are one wrong type.",
        "005": "smart home calls: a wrong-type enum value is the wrong type only."}
VERIFIER = '''"""Use case {case} of schema-call-check: {what}"""

from calls import answer, check_answer

EXPECTED = answer("{case}")  # from the case's tools.json and calls.jsonl


def check(run):
    return check_answer(run, EXPECTED)
'''

for case, tools in TOOLS.items():
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "tools.json").write_text(json.dumps(tools, indent=2) + "\n", encoding="utf-8")
    (folder / "calls.jsonl").write_text("".join(json.dumps({"id": i, "name": n, "arguments": a}) + "\n"
                                                for i, n, a in CALLS[case]), encoding="utf-8")
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py",
            "files": {name: f"use-cases/files/{case}/{name}" for name in ("tools.json", "calls.jsonl")}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, what=WHAT[case]),
                                                            encoding="utf-8")
    schemas = {tool["name"]: tool["parameters"] for tool in tools}
    theirs = [f"{i}: " + (", ".join(f"{p} {k.value}" for p, k in sorted(judge(schemas[n], read_object(a)[0], n),
                                                                     key=lambda pk: (pk[0], pk[1].value))) or "valid")
              for i, n, a in CALLS[case]]
    mine = answer(case)
    print(case, "matches the student's judge" if mine == theirs else f"DIFFERS {theirs}")
    for line in mine:
        print("   ", line)
