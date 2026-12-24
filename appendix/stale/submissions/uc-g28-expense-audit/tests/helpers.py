"""What the tests share: paths, the scenarios, the hand-written cases, and values built the way
NanoAgent's sandbox builds them (build_output from plain JSON)."""

import copy
import json
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import ScenarioInput, UcAuditOutput, UcScenario
from plugin import compute_uc_audit

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "plugin" / "data"
TASK = "audit-uc-expense-report"
SCENARIOS = [member.value for member in UcScenario]


def case(scenario):
    """The hand-written case: {scenario, note, expected, broken: [{why, edit, reason}]}."""
    return json.loads((ROOT / "tests" / "cases" / f"{scenario}.json").read_text(encoding="utf-8"))


def report(scenario):
    """The scenario's report file, as plain JSON."""
    return json.loads((DATA / "scenarios" / f"{scenario}.json").read_text(encoding="utf-8"))


def broken_output(output, edit):
    """``output`` with one hand-written edit applied, its keys in this order: drop_flag [ids],
    add_flag [[id, reason]], set_reason {id: reason}, duplicate_flag [ids], set_total n."""
    flags = copy.deepcopy(output["flags"])
    flags = [flag for flag in flags if flag["line_id"] not in edit.get("drop_flag", [])]
    flags += [{"line_id": lid, "reason": reason} for lid, reason in edit.get("add_flag", [])]
    for flag in flags:
        flag["reason"] = edit.get("set_reason", {}).get(flag["line_id"], flag["reason"])
    for lid in edit.get("duplicate_flag", []):
        flags.append(copy.deepcopy(next(flag for flag in flags if flag["line_id"] == lid)))
    return {"flags": flags, "total_reimbursable_cents": edit.get("set_total", output["total_reimbursable_cents"])}


def arguments(scenario):
    return build_output({"scenario": scenario}, ScenarioInput)


def reference(scenario):
    """The pinned reference, as NanoAgent pins it: the reference tool's output, built into its class."""
    return build_output(plain_output(compute_uc_audit(arguments(scenario))), UcAuditOutput)


def verdict(scenario, output, *, pinned=True):
    """verify_task on a plain-JSON submission, with the reference pinned as in a real run."""
    return verifier.verify_task(
        TASK, arguments(scenario), build_output(output, UcAuditOutput), reference(scenario) if pinned else None, "."
    )
