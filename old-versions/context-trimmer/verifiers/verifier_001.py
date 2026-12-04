"""Use case 001 of context-trimmer: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/context-trimmer/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'answer.json': {'task': {'conversations': 'tests/fixtures/conversations.json'},
                 'run': 'a1b2c3d4e5f60708',
                 'trims': [{'conversation': 'steady',
                            'kept': ['s1', 'u1', 'a1', 'c1', 'r1', 'a2', 'u2'],
                            'evicted': [],
                            'total': 120,
                            'status': 'unchanged'},
                           {'conversation': 'one_over',
                            'kept': ['s1', 'u1', 'a1', 'c1', 'a2', 'u2'],
                            'evicted': ['r1'],
                            'total': 95,
                            'status': 'trimmed'},
                           {'conversation': 'two_phase',
                            'kept': ['s1', 'c2', 'a3', 'u2'],
                            'evicted': ['r1', 'r2', 'u1', 'a1', 'c1', 'a2'],
                            'total': 83,
                            'status': 'trimmed'},
                           {'conversation': 'overflow',
                            'kept': ['s1', 'u2'],
                            'evicted': ['r1', 'u1', 'a1', 'c1'],
                            'total': 85,
                            'status': 'overflow'}]},
 'reports/a1b2c3d4e5f60708/run.json': {'run': 'a1b2c3d4e5f60708'},
 'reports/a1b2c3d4e5f60708/conversations.json': {'run': 'a1b2c3d4e5f60708',
                                                 'conversations': 'tests/fixtures/conversations.json',
                                                 'sha256': '0000000000000000000000000000000000000000000000000000000000000000'},
 'reports/a1b2c3d4e5f60708/trims.json': {'task': {'conversations': 'tests/fixtures/conversations.json'},
                                         'trims': {'steady': {'kept': ['s1',
                                                                       'u1',
                                                                       'a1',
                                                                       'c1',
                                                                       'r1',
                                                                       'a2',
                                                                       'u2'],
                                                              'evicted': [],
                                                              'total': 120,
                                                              'status': 'unchanged'},
                                                   'one_over': {'kept': ['s1', 'u1', 'a1', 'c1', 'a2', 'u2'],
                                                                'evicted': ['r1'],
                                                                'total': 95,
                                                                'status': 'trimmed'},
                                                   'two_phase': {'kept': ['s1', 'c2', 'a3', 'u2'],
                                                                 'evicted': ['r1',
                                                                             'r2',
                                                                             'u1',
                                                                             'a1',
                                                                             'c1',
                                                                             'a2'],
                                                                 'total': 83,
                                                                 'status': 'trimmed'},
                                                   'overflow': {'kept': ['s1', 'u2'],
                                                                'evicted': ['r1', 'u1', 'a1', 'c1'],
                                                                'total': 85,
                                                                'status': 'overflow'}}}}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    import os
    from pathlib import Path

    root = Path(workspace)
    MAX_FILE_BYTES = 4_000_000
    REQUIRED_RUN = "a1b2c3d4e5f60708"
    REQUIRED_SOURCE = "tests/fixtures/conversations.json"
    ROLES = ("system", "user", "assistant", "tool_call", "tool_result")
    UNCHANGED, TRIMMED, OVERFLOW = "unchanged", "trimmed", "overflow"

    def read_relative(name):
        if not isinstance(name, str) or not name:
            return None, "not a file name"
        parts = Path(name).parts
        if os.pardir in parts:
            return None, "must name a file inside the workspace"
        path = root / name
        if not path.is_file():
            return None, "missing"
        if path.stat().st_size > MAX_FILE_BYTES:
            return None, "too large"
        try:
            return path.read_text(encoding="utf-8"), None
        except (OSError, UnicodeError):
            return None, "unreadable"

    def read_json_relative(name):
        text, problem = read_relative(name)
        if problem:
            return None, problem
        try:
            return json.loads(text), None
        except (ValueError, RecursionError):
            return None, "not JSON"

    def parse_conversations(data):
        if not isinstance(data, dict) or not isinstance(data.get("conversations"), list) or not data["conversations"]:
            return None, "a conversations file holds a conversations list with at least one conversation"
        names = set()
        made = []
        for entry in data["conversations"]:
            if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not entry["name"].strip():
                return None, "every conversation has a name"
            name = entry["name"]
            if name in names:
                return None, f"conversation {name!r} is listed twice"
            names.add(name)
            limit = entry.get("limit")
            if not isinstance(limit, int) or isinstance(limit, bool) or limit < 0:
                return None, f"{name}: limit is a whole number of 0 or more"
            messages_value = entry.get("messages")
            if not isinstance(messages_value, list) or not messages_value:
                return None, f"{name}: a conversation holds at least one message"
            ids = set()
            calls = set()
            messages = []
            for item in messages_value:
                if not isinstance(item, dict):
                    return None, f"{name}: every message is an object"
                identifier = item.get("id")
                role = item.get("role")
                if not isinstance(identifier, str) or not identifier.strip():
                    return None, f"{name}: every message has an id"
                if identifier in ids:
                    return None, f"{name}: id {identifier!r} is used twice"
                if role not in ROLES:
                    return None, f"{name}/{identifier}: role is one of {sorted(ROLES)}, not {role!r}"
                tokens = item.get("tokens")
                if not isinstance(tokens, int) or isinstance(tokens, bool) or tokens < 0:
                    return None, f"{name}/{identifier}: tokens is a whole number of 0 or more"
                answers = item.get("answers")
                if role == "tool_result":
                    if not isinstance(answers, str) or answers not in calls:
                        return None, f"{name}/{identifier}: a tool_result answers a tool_call that comes before it"
                elif answers is not None:
                    return None, f"{name}/{identifier}: only a tool_result answers a tool_call"
                if role == "tool_call":
                    calls.add(identifier)
                ids.add(identifier)
                messages.append({"id": identifier, "role": role, "tokens": tokens, "answers": answers})
            made.append({"name": name, "limit": limit, "messages": messages})
        return made, None

    def trim(conversation):
        messages = conversation["messages"]
        limit = conversation["limit"]
        order = [m["id"] for m in messages]
        tokens = {m["id"]: m["tokens"] for m in messages}
        total = sum(tokens.values())
        if total <= limit:
            return {"kept": list(order), "evicted": [], "total": total, "status": UNCHANGED}
        safe = {m["id"] for m in messages if m["role"] == "system"}
        users = [m["id"] for m in messages if m["role"] == "user"]
        if users:
            safe.add(users[-1])
        gone = set()
        evicted = []
        answer_of = {m["answers"]: m["id"] for m in messages if m["role"] == "tool_result"}

        def take(identifier):
            nonlocal total
            gone.add(identifier)
            evicted.append(identifier)
            total -= tokens[identifier]

        for m in messages:
            if total <= limit:
                break
            if m["role"] == "tool_result" and m["id"] not in gone and m["id"] not in safe:
                take(m["id"])
        for m in messages:
            if total <= limit:
                break
            if m["id"] not in gone and m["id"] not in safe:
                take(m["id"])
                answer = answer_of.get(m["id"])
                if m["role"] == "tool_call" and answer is not None and answer not in gone:
                    take(answer)
        return {
            "kept": [identifier for identifier in order if identifier not in gone],
            "evicted": evicted,
            "total": total,
            "status": OVERFLOW if total > limit else TRIMMED,
        }

    def expected(conversations):
        return [{"conversation": c["name"], **trim(c)} for c in conversations]

    def shape_problem(conversations, trims):
        known = {c["name"]: {m["id"] for m in c["messages"]} for c in conversations}
        listed = []
        for entry in trims:
            if not isinstance(entry, dict) or set(entry) != {"conversation", "kept", "evicted", "total", "status"}:
                return "every trim entry is an object with exactly conversation, kept, evicted, total and status"
            name = entry.get("conversation")
            if not isinstance(name, str) or name not in known:
                return f"{name!r} is not a conversation in this file"
            listed.append(name)
        if len(listed) != len(set(listed)):
            repeated = next(n for n in listed if listed.count(n) > 1)
            return f"{repeated} is reported twice"
        for entry in trims:
            name = entry["conversation"]
            ids = known[name]
            for field in ("kept", "evicted"):
                values = entry.get(field)
                if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
                    return f"{name}: {field} must be a list of message ids"
                outside = [v for v in values if v not in ids]
                if outside:
                    return f"{name}: {outside[0]!r} is not a message in it"
                if len(set(values)) != len(values):
                    return f"{name}: {field} names a message twice"
            kept = entry.get("kept", [])
            evicted = entry.get("evicted", [])
            if set(kept) & set(evicted):
                return f"{name}: {min(set(kept) & set(evicted))} is both kept and evicted"
            if set(kept) | set(evicted) != ids:
                return f"{name}: every message is either kept or evicted"
            total = entry.get("total")
            if not isinstance(total, int) or isinstance(total, bool) or total < 0:
                return f"{name}: the total is a whole number"
        return None

    # Read and validate answer.json
    answer, problem = read_json_relative("answer.json")
    if problem == "missing":
        return {"correct": False, "reason": "answer.json is missing"}
    if problem:
        return {"correct": False, "reason": f"answer.json is {problem}"}
    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json is not an object"}
    if "refused" in answer:
        return {"correct": False, "reason": "answer.json is refused"}
    if set(answer) != {"task", "run", "trims"}:
        return {"correct": False, "reason": f"answer.json has the fields {sorted(answer)}, not ['run', 'task', 'trims']"}

    # Load the conversations file
    source_text, problem = read_relative(REQUIRED_SOURCE)
    if problem:
        return {"correct": False, "reason": f"{REQUIRED_SOURCE}: {problem}"}
    try:
        source_data = json.loads(source_text)
    except (ValueError, RecursionError):
        return {"correct": False, "reason": f"{REQUIRED_SOURCE} is not JSON"}
    conversations, problem = parse_conversations(source_data)
    if problem:
        return {"correct": False, "reason": f"{REQUIRED_SOURCE}: {problem}"}

    # Check task field
    task = answer.get("task")
    if task != {"conversations": REQUIRED_SOURCE}:
        return {"correct": False, "reason": "answer.json task does not name tests/fixtures/conversations.json"}

    # Check run
    run = answer.get("run")
    if run != REQUIRED_RUN:
        return {"correct": False, "reason": f"answer.json run is {run!r}, not {REQUIRED_RUN!r}"}

    # Check trims list
    trims = answer.get("trims")
    if not isinstance(trims, list):
        return {"correct": False, "reason": "answer.json trims is not a list"}

    # Basic shape
    bad_shape = shape_problem(conversations, trims)
    if bad_shape:
        return {"correct": False, "reason": f"answer.json: {bad_shape}"}

    # Compare with expected
    wanted = expected(conversations)
    got_names = [entry["conversation"] for entry in trims]
    want_names = [entry["conversation"] for entry in wanted]
    if got_names != want_names:
        if len(got_names) != len(want_names):
            return {"correct": False, "reason": "answer.json: not every conversation is reported exactly once"}
        return {"correct": False, "reason": "answer.json: the conversations are not in the file's order"}

    for want, got in zip(wanted, trims):
        for field in ("kept", "evicted", "total", "status"):
            if got.get(field) != want[field]:
                return {"correct": False, "reason": f"answer.json: {want['conversation']} {field} is {got.get(field)!r}, expected {want[field]!r}"}

    # Check marker, receipt, report files
    marker_path = f"reports/{REQUIRED_RUN}/run.json"
    marker, problem = read_json_relative(marker_path)
    if problem == "missing":
        return {"correct": False, "reason": f"{marker_path} is missing"}
    if problem:
        return {"correct": False, "reason": f"{marker_path} is {problem}"}
    if not isinstance(marker, dict) or marker.get("run") != REQUIRED_RUN:
        return {"correct": False, "reason": f"{marker_path} is not the marker of run {REQUIRED_RUN}"}

    receipt_path = f"reports/{REQUIRED_RUN}/conversations.json"
    receipt, problem = read_json_relative(receipt_path)
    if problem == "missing":
        return {"correct": False, "reason": f"{receipt_path} is missing"}
    if problem:
        return {"correct": False, "reason": f"{receipt_path} is {problem}"}
    if not isinstance(receipt, dict) or receipt.get("run") != REQUIRED_RUN:
        return {"correct": False, "reason": f"{receipt_path} does not name run {REQUIRED_RUN}"}
    if receipt.get("conversations") != REQUIRED_SOURCE:
        return {"correct": False, "reason": f"{receipt_path} does not name {REQUIRED_SOURCE}"}

    saved_path = f"reports/{REQUIRED_RUN}/trims.json"
    saved, problem = read_json_relative(saved_path)
    if problem == "missing":
        return {"correct": False, "reason": f"{saved_path} is missing"}
    if problem:
        return {"correct": False, "reason": f"{saved_path} is {problem}"}
    if not isinstance(saved, dict) or not isinstance(saved.get("task"), dict) or saved.get("task") != {"conversations": REQUIRED_SOURCE}:
        return {"correct": False, "reason": f"{saved_path} was altered: it must hold task and trims"}
    saved_trims = saved.get("trims")
    if not isinstance(saved_trims, dict):
        return {"correct": False, "reason": f"{saved_path} was altered: trims must be an object"}

    for name, entry in saved_trims.items():
        if not isinstance(entry, dict):
            return {"correct": False, "reason": f"{saved_path} was altered: {name}'s entry must be an object"}
        for field in ("kept", "evicted"):
            values = entry.get(field)
            if not isinstance(values, list) or any(not isinstance(v, str) for v in values):
                return {"correct": False, "reason": f"{saved_path} was altered: {name}'s {field} must be message ids"}
        total = entry.get("total")
        if not isinstance(total, int) or isinstance(total, bool):
            return {"correct": False, "reason": f"{saved_path} was altered: {name}'s total must be a whole number"}
        if not isinstance(entry.get("status"), str):
            return {"correct": False, "reason": f"{saved_path} was altered: {name}'s status must be a name"}

    if len(saved_trims) != len(trims):
        return {"correct": False, "reason": f"{saved_path} does not hold the same conversations as answer.json"}
    for entry in trims:
        name = entry["conversation"]
        if name not in saved_trims:
            return {"correct": False, "reason": f"{saved_path} does not hold {name}"}
        saved_entry = saved_trims[name]
        for field in ("kept", "evicted", "total", "status"):
            if saved_entry.get(field) != entry[field]:
                return {"correct": False, "reason": f"{name} reads differently in the submission than in the saved report"}

    return {"correct": True, "reason": "All checks hold"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
