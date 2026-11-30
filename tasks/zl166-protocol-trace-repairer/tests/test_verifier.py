from slimconfig import build_output

import verifier
from contract import RepairInput, RepairOutput

BASE = {
    "states": ["idle", "open", "done"],
    "initial": "idle",
    "accepting": ["done"],
    "transitions": [
        {"source": "idle", "event": "open", "target": "open"},
        {"source": "open", "event": "close", "target": "done"},
    ],
}


def verdict(given, made):
    return verifier.verify_task(
        "repair-protocol-trace", build_output(given, RepairInput), build_output(made, RepairOutput), None, "."
    )


def test_insert_and_wrong_repair():
    given = BASE | {"trace": ["open"]}
    made = {"kind": "insert", "index": 1, "event": "close", "repaired_trace": ["open", "close"], "final_state": "done"}
    assert verdict(given, made)["valid"] is True
    assert verdict(given, made | {"index": 0})["valid"] is False


def test_none_unrepairable_and_bad_machine():
    assert (
        verdict(
            BASE | {"trace": ["open", "close"]},
            {"kind": "none", "index": -1, "event": "", "repaired_trace": ["open", "close"], "final_state": "done"},
        )["valid"]
        is True
    )
    assert (
        verdict(
            BASE | {"trace": ["x", "x", "x"]},
            {"kind": "unrepairable", "index": -1, "event": "", "repaired_trace": [], "final_state": ""},
        )["valid"]
        is True
    )
    bad = build_output(BASE | {"transitions": BASE["transitions"] * 2, "trace": []}, RepairInput)
    assert verifier.verify_input("repair_trace", bad)["valid"] is False
