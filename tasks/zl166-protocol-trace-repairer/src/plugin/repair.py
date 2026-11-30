from contract import RepairKind, RepairOutput

ORDER = {RepairKind.DELETE: 0, RepairKind.INSERT: 1, RepairKind.REPLACE: 2}


def validate(value):
    states = set(value.states)
    if (
        not 2 <= len(value.states) <= 8
        or len(states) != len(value.states)
        or value.initial not in states
        or not value.accepting
        or not set(value.accepting) <= states
    ):
        raise ValueError("invalid states")
    keys = [(item.source, item.event) for item in value.transitions]
    if len(keys) != len(set(keys)) or any(
        item.source not in states or item.target not in states or not item.event for item in value.transitions
    ):
        raise ValueError("transitions must be deterministic and reference known states")
    if len(value.trace) > 12:
        raise ValueError("trace is too long")


def run(value, trace):
    table = {(item.source, item.event): item.target for item in value.transitions}
    state = value.initial
    for event in trace:
        if (state, event) not in table:
            return ""
        state = table[(state, event)]
    return state if state in value.accepting else ""


def repair_trace(value, workspace):
    validate(value)
    final = run(value, value.trace)
    if final:
        return RepairOutput(kind=RepairKind.NONE, index=-1, event="", repaired_trace=value.trace, final_state=final)
    events = sorted({item.event for item in value.transitions})
    choices = []
    for index in range(len(value.trace)):
        candidate = value.trace[:index] + value.trace[index + 1 :]
        final = run(value, candidate)
        if final:
            choices.append((index, ORDER[RepairKind.DELETE], "", RepairKind.DELETE, candidate, final))
    for index in range(len(value.trace) + 1):
        for event in events:
            candidate = value.trace[:index] + [event] + value.trace[index:]
            final = run(value, candidate)
            if final:
                choices.append((index, ORDER[RepairKind.INSERT], event, RepairKind.INSERT, candidate, final))
    for index in range(len(value.trace)):
        for event in events:
            if event == value.trace[index]:
                continue
            candidate = value.trace[:index] + [event] + value.trace[index + 1 :]
            final = run(value, candidate)
            if final:
                choices.append((index, ORDER[RepairKind.REPLACE], event, RepairKind.REPLACE, candidate, final))
    if not choices:
        return RepairOutput(kind=RepairKind.UNREPAIRABLE, index=-1, event="", repaired_trace=[], final_state="")
    index, _, event, kind, candidate, final = min(choices)
    return RepairOutput(kind=kind, index=index, event=event, repaired_trace=candidate, final_state=final)
