"""A task, its answer key, its gold output and the verdict on an output, as the host would run them."""

from __future__ import annotations

import copy
from pathlib import Path

from slimconfig import build_output, plain_output

import verifier
from contract import ClusterInput, ClusterOutput, Dataset, PinOutput
from plugin import pin_clusters

TASK = "cluster-concepts"
DATASETS = [dataset.value for dataset in Dataset]
THRESHOLDS = [0, 70, 85, 100]
WORKSPACE = Path(".")  # the tools take the workspace and leave it untouched
PINNED = object()  # the verdict's default reference: the task's own answer key


def task_for(dataset: str, threshold: int = 85) -> dict:
    return {"dataset": dataset, "threshold": threshold}


def pin_for(task: dict):
    return pin_clusters(build_output(task, ClusterInput), WORKSPACE)


def gold(task: dict) -> dict:
    return plain_output(pin_for(task).expected)


def verdict(task: dict, output: dict, reference=PINNED, workspace: str = ".") -> dict:
    """The verdict, with every value built from plain JSON as the verifier's sandbox builds it."""
    reference = build_output(plain_output(pin_for(task)), PinOutput) if reference is PINNED else reference
    return verifier.verify_task(TASK, build_output(task, ClusterInput), build_output(output, ClusterOutput), reference, workspace)


def with_groups(output: dict, groups: list[list[str]]) -> dict:
    """``output`` with its clusters replaced by ``groups``, as given, each named by its first member."""
    changed = copy.deepcopy(output)
    changed["clusters"] = [{"name": members[0] if members else "", "members": members} for members in groups]
    return changed


def groups_of(output: dict) -> list[list[str]]:
    return [cluster["members"] for cluster in output["clusters"]]


def regrouped(output: dict, groups: list[list[str]]) -> dict:
    """``output`` with every cluster that shares a member with one of ``groups`` replaced by it, then the
    clusters sorted and named as the rules ask: a well-formed output with different clusters."""
    touched = {member for members in groups for member in members}
    kept = [members for members in groups_of(output) if not touched & set(members)]
    return with_groups(output, sorted([sorted(members) for members in kept + groups]))


def failed(found: dict) -> list[str]:
    return [entry["id"] for entry in found["details"]["constraints"] if entry["ok"] is False]


def unchecked(found: dict) -> list[str]:
    return [entry["id"] for entry in found["details"]["constraints"] if entry["ok"] is None]
