"""A task, its answer key, its gold output and the verdict on an output, as the host would run them."""

from __future__ import annotations

import copy
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import AgreementInput, AgreementOutput, Dataset, PinOutput
from plugin import pin_agreement

TASK = "rater-agreement"
DATASETS = [dataset.value for dataset in Dataset]
# The README's suggested queries, all raters and one subset per dataset: the RUSH Lab runs use these.
QUERIES = {
    "small": [["R1", "R2", "R3"], ["R1", "R2"]],
    "standard": [["R1", "R2", "R3", "R4"], ["R1", "R2", "R3"]],
    "edge-cases": [["R1", "R2", "R3", "R4"], ["R2", "R4"]],
}
# Test-only edge-cases selections for the kappa values the suggested queries cannot reach together.
KAPPA_NULL, KAPPA_ONE, KAPPA_NEGATIVE = ["R2", "R3"], ["R1", "R2"], ["R3", "R4"]
WORKSPACE = Path(".")  # the tools take the workspace and leave it untouched
PINNED = object()  # the verdict's default reference: the task's own answer key


def task_for(dataset: str, raters: list[str]) -> dict:
    return {"dataset": dataset, "raters": list(raters)}


def pin_for(task: dict):
    return pin_agreement(build_output(task, AgreementInput), WORKSPACE)


def gold(task: dict) -> dict:
    return plain_output(pin_for(task).expected)


def reference_for(task: dict):
    """The task's answer key, built from plain JSON as the verifier's sandbox builds it."""
    return build_output(plain_output(pin_for(task)), PinOutput)


def verdict(task: dict, output: dict, reference=PINNED, workspace: str = ".") -> dict:
    """The verdict, with every value built from plain JSON as the verifier's sandbox builds it."""
    reference = reference_for(task) if reference is PINNED else reference
    return verifier.verify_task(TASK, build_output(task, AgreementInput), build_output(output, AgreementOutput), reference, workspace)


def with_fields(output: dict, changes: dict) -> dict:
    """``output`` with graded fields replaced, by their verdict names: "complete_gaps", "novel votes",
    "kappa" (a {numerator, denominator} or None), "G04 majority" or "G04 unanimous"."""
    changed = copy.deepcopy(output)
    totals = {total["label"]: total for total in changed["label_totals"]}
    gaps = {gap["gap_id"]: gap for gap in changed["gaps"]}
    for field, value in changes.items():
        if field in ("complete_gaps", "kappa"):
            changed[field] = value
        elif field.endswith(" votes"):
            totals[field.removesuffix(" votes")]["votes"] = value
        else:
            gap_id, key = field.split(" ")
            gaps[gap_id][key] = value
    return changed


def kappa(numerator: int, denominator: int) -> dict:
    return {"numerator": numerator, "denominator": denominator}


def failed(found: dict) -> list[str]:
    return [entry["id"] for entry in found["details"]["constraints"] if entry["ok"] is False]


def unchecked(found: dict) -> list[str]:
    return [entry["id"] for entry in found["details"]["constraints"] if entry["ok"] is None]
