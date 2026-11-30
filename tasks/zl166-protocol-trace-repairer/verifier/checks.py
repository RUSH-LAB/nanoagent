from contract import RepairKind, RepairOutput

ORDER = {RepairKind.DELETE: 0, RepairKind.INSERT: 1, RepairKind.REPLACE: 2}


def result(valid, message):
    return {"valid": valid, "score": float(valid), "message": message, "details": {}}


def problem(value):
    states = set(value.states)
    keys = [(item.source, item.event) for item in value.transitions]
    if (
        not 2 <= len(states) == len(value.states) <= 8
        or value.initial not in states
        or not value.accepting
        or not set(value.accepting) <= states
    ):
        return "invalid state declaration"
    if len(keys) != len(set(keys)) or any(
        item.source not in states or item.target not in states or not item.event for item in value.transitions
    ):
        return "invalid deterministic transitions"
    if len(value.trace) > 12:
        return "trace is too long"
    return None


def replay(value, trace):
    table = {(item.source, item.event): item.target for item in value.transitions}
    state = value.initial
    for event in trace:
        if (state, event) not in table:
            return ""
        state = table[(state, event)]
    return state if state in value.accepting else ""


def expected(value):
    final = replay(value, value.trace)
    if final:
        return RepairOutput(kind=RepairKind.NONE, index=-1, event="", repaired_trace=value.trace, final_state=final)
    events = sorted({item.event for item in value.transitions})
    choices = []
    for index in range(len(value.trace)):
        candidate = value.trace[:index] + value.trace[index + 1 :]
        final = replay(value, candidate)
        if final:
            choices.append((index, 0, "", RepairKind.DELETE, candidate, final))
    for index in range(len(value.trace) + 1):
        for event in events:
            candidate = value.trace[:index] + [event] + value.trace[index:]
            final = replay(value, candidate)
            if final:
                choices.append((index, 1, event, RepairKind.INSERT, candidate, final))
    for index in range(len(value.trace)):
        for event in events:
            if event != value.trace[index]:
                candidate = value.trace[:index] + [event] + value.trace[index + 1 :]
                final = replay(value, candidate)
                if final:
                    choices.append((index, 2, event, RepairKind.REPLACE, candidate, final))
    if not choices:
        return RepairOutput(kind=RepairKind.UNREPAIRABLE, index=-1, event="", repaired_trace=[], final_state="")
    index, _, event, kind, candidate, final = min(choices)
    return RepairOutput(kind=kind, index=index, event=event, repaired_trace=candidate, final_state=final)
