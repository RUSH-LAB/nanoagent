"""What the tests share: paths, the scenarios, the hand-written cases, and values built the way
NanoAgent's sandbox builds them (build_output from plain JSON)."""

import copy
import json
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import AiibScenario, DelegationOutput, ScenarioInput
from plugin import compute_delegation_entitlements

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "plugin" / "data"
TASK = "entitle-aiib-delegation"
SCENARIOS = [member.value for member in AiibScenario]


def case(scenario):
    """The hand-written case: {scenario, note, expected, broken: [{why, edit, reason}]}."""
    return json.loads((ROOT / "tests" / "cases" / f"{scenario}.json").read_text(encoding="utf-8"))


def broken_output(output, edit):
    """``output`` with one hand-written edit applied: {"set": {traveler: {field: value}}}, {"drop": traveler},
    {"duplicate": traveler} or {"add": person id} (a copy of the first entry under that id)."""
    travelers = copy.deepcopy(output["travelers"])
    if "set" in edit:
        for item in travelers:
            item.update(edit["set"].get(item["traveler_id"], {}))
    if "drop" in edit:
        travelers = [item for item in travelers if item["traveler_id"] != edit["drop"]]
    if "duplicate" in edit:
        travelers.append(copy.deepcopy(next(item for item in travelers if item["traveler_id"] == edit["duplicate"])))
    if "add" in edit:
        travelers.append({**copy.deepcopy(travelers[0]), "traveler_id": edit["add"]})
    return {"travelers": travelers}


def arguments(scenario):
    return build_output({"scenario": scenario}, ScenarioInput)


def reference(scenario):
    """The pinned reference, as NanoAgent pins it: the reference tool's output, built into its class."""
    return build_output(plain_output(compute_delegation_entitlements(arguments(scenario))), DelegationOutput)


def verdict(scenario, output, *, pinned=True):
    """verify_task on a plain-JSON submission, with the reference pinned as in a real run."""
    return verifier.verify_task(
        TASK, arguments(scenario), build_output(output, DelegationOutput), reference(scenario) if pinned else None, "."
    )
