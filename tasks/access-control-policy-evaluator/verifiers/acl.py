"""The two CSV files the skill asks for, computed with the student's evaluator from a case's policy export (or the policy its message gives), and the check."""

import csv
import io
import json
from pathlib import Path

from contract import Effect, Group, PolicyInput, PrincipalType, Resource, Rule
from policy import evaluate_policy

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


def export(case: str) -> dict:
    """Case ``case``'s policy.json."""
    return json.loads((CASES / case / "policy.json").read_text(encoding="utf-8"))


def policy(data: dict) -> PolicyInput:
    """A policy (an export, or what the message says) as the evaluator's input, with the skill's defaults for every field left out."""
    return PolicyInput(
        users=data.get("users", []),
        actions=data.get("actions", []),
        groups=[Group(item["group_id"], item.get("member_users", []), item.get("member_groups", [])) for item in data.get("groups", [])],
        resources=[Resource(item["resource_id"], item.get("parent_id"), item.get("inherit", True)) for item in data.get("resources", [])],
        rules=[
            Rule(
                item["rule_id"],
                PrincipalType(item["principal_type"]),
                item["principal_id"],
                item["resource_id"],
                item["actions"],
                Effect(item["effect"]),
                item.get("propagate", False),
            )
            for item in data.get("rules", [])
        ],
    )


def table(rows: list[list[str]]) -> str:
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


def expected(case: str, data: dict | None = None) -> dict[str, str]:
    """memberships.csv and decisions.csv for case ``case``: from ``data`` when the message gives the policy, else its export."""
    result = evaluate_policy(policy(export(case) if data is None else data), CASES / case)
    memberships = [["user", "groups"]] + [[row.user_id, ";".join(row.group_ids)] for row in result.memberships]
    decisions = [["user", "resource", "action", "allowed", "reason", "allow_rules", "deny_rules"]] + [
        [row.user_id, row.resource_id, row.action, "true" if row.allowed else "false", row.reason.value, ";".join(row.allow_rule_ids), ";".join(row.deny_rule_ids)]
        for row in result.decisions
    ]
    return {"memberships.csv": table(memberships), "decisions.csv": table(decisions)}


def rows(text: str) -> list[list[str]]:
    return [[cell.strip() for cell in row] for row in csv.reader(io.StringIO(text)) if any(cell.strip() for cell in row)]


def check_files(run, expected: dict[str, str]) -> dict:
    for name, text in expected.items():
        want = rows(text)
        path = Path(run) / "workspace" / name
        if not path.is_file():
            return {"correct": False, "reason": f"there is no {name}"}
        try:
            got = rows(path.read_text(encoding="utf-8-sig"))
        except (UnicodeDecodeError, csv.Error) as error:
            return {"correct": False, "reason": f"{name} is not a readable CSV: {error}"}
        if not got or got[0] != want[0]:
            return {"correct": False, "reason": f"{name}'s header is {','.join(got[0]) if got else None}, not {','.join(want[0])}"}
        for index, (mine, theirs) in enumerate(zip(got[1:], want[1:]), start=1):
            if mine != theirs:
                return {"correct": False, "reason": f"row {index} of {name} is {','.join(mine)}, not {','.join(theirs)}"}
        if len(got) != len(want):
            return {"correct": False, "reason": f"{name} has {len(got) - 1} rows, not {len(want) - 1}"}
    return {"correct": True, "reason": "memberships.csv and decisions.csv are right"}
