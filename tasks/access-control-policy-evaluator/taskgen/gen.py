"""Write the five policy exports of access-control-policy-evaluator and check that no case is degenerate.

Run: uv run --no-project python gen.py <repo>   (from anywhere)
Each plausible mistake below is an evaluator variant; every one must change the files of at least one case, and the
right variant must agree with the student's evaluator (the verifiers' solver) on every case.
"""

import json
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/access-control-policy-evaluator"
sys.path.insert(0, str(TASK / "verifiers"))
import acl  # noqa: E402


def group(gid, users=(), groups=()):
    item = {"group_id": gid, "member_users": list(users)}
    if groups:
        item["member_groups"] = list(groups)
    return item


def res(rid, parent=None, inherit=None):
    item = {"resource_id": rid, "parent_id": parent}
    if inherit is not None:
        item["inherit"] = inherit
    return item


def rule(rid, kind, who, on, actions, effect, propagate=None):
    item = {"rule_id": rid, "principal_type": kind, "principal_id": who, "resource_id": on, "actions": actions, "effect": effect}
    if propagate is not None:
        item["propagate"] = propagate
    return item


CASES = {
    # A design studio's shared drive: nested staff group, a contracts folder that stops inheriting, a contractor deny
    # that beats a direct allow, group IDs whose case decides their order.
    "001": {
        "users": ["ben", "carla", "dev", "mia"],
        "actions": ["edit", "view"],
        "groups": [group("Design", ["mia", "ben"]), group("all-staff", ["carla", "dev"], ["Design"]), group("contractors", ["dev"])],
        "resources": [
            res("Clients"),
            res("Clients/Acme", "Clients"),
            res("Clients/Acme/Contracts", "Clients/Acme", False),
            res("Clients/Acme/Invoices", "Clients/Acme"),
            res("Templates"),
        ],
        "rules": [
            rule("staff-view", "group", "all-staff", "Clients", ["view"], "allow", True),
            rule("design-edit", "group", "Design", "Clients", ["edit"], "allow", True),
            rule("contractors-no-edit", "group", "contractors", "Clients", ["edit"], "deny", True),
            rule("dev-acme-edit", "user", "dev", "Clients/Acme", ["edit"], "allow", True),
            rule("mia-contracts", "user", "mia", "Clients/Acme/Contracts", ["edit", "view"], "allow"),
            rule("carla-invoices", "user", "carla", "Clients/Acme/Invoices", ["edit", "view"], "allow", False),
            rule("templates-view", "group", "all-staff", "Templates", ["view"], "allow"),
            rule("ben-templates", "user", "ben", "Templates", ["edit"], "allow"),
        ],
    },
    # Infrastructure: admins and sre nest in each other, oncall nests sre, a two-group cycle with no users at all,
    # a non-propagating deny deep down and a user with no group.
    "002": {
        "users": ["dana", "eli", "fay", "gus", "hana"],
        "actions": ["delete", "read", "write"],
        "groups": [
            group("admins", ["dana"], ["sre"]),
            group("sre", ["eli"], ["admins"]),
            group("oncall", [], ["sre"]),
            group("ghosts", [], ["phantoms"]),
            group("phantoms", [], ["ghosts"]),
            group("everyone", ["fay", "gus"], ["oncall"]),
        ],
        "resources": [res("prod"), res("prod/db", "prod", True), res("prod/db/backups", "prod/db", True), res("staging")],
        "rules": [
            rule("r-everyone-read", "group", "everyone", "prod", ["read"], "allow", True),
            rule("r-oncall-write", "group", "oncall", "prod/db", ["write", "delete"], "allow", True),
            rule("r-ghost-all", "group", "ghosts", "prod", ["read", "write", "delete"], "allow", True),
            rule("r-backup-nodelete", "group", "everyone", "prod/db/backups", ["delete"], "deny", False),
            rule("r-hana-staging", "user", "hana", "staging", ["read", "write"], "allow", False),
            rule("r-gus-staging-deny", "user", "gus", "staging", ["write"], "deny", True),
            rule("r-staging-read", "group", "everyone", "staging", ["read"], "allow", True),
        ],
    },
    # A legal folder that stops inheriting, its own propagating rule flowing two levels down, and an archive below it
    # that stops inheriting again.
    "003": {
        "users": ["ivan", "jo", "kai"],
        "actions": ["read", "write"],
        "groups": [group("staff", ["ivan", "jo", "kai"]), group("legal", ["jo"])],
        "resources": [
            res("drive"),
            res("drive/legal", "drive", False),
            res("drive/legal/contracts", "drive/legal"),
            res("drive/legal/contracts/2024", "drive/legal/contracts"),
            res("drive/legal/contracts/archive", "drive/legal/contracts", False),
            res("drive/shared", "drive"),
        ],
        "rules": [
            rule("staff-read", "group", "staff", "drive", ["read"], "allow", True),
            rule("ivan-deny", "user", "ivan", "drive", ["read", "write"], "deny", True),
            rule("legal-read", "group", "legal", "drive/legal", ["read"], "allow", True),
            rule("legal-write", "group", "legal", "drive/legal", ["write"], "allow"),
            rule("kai-contracts", "user", "kai", "drive/legal/contracts", ["read"], "allow", True),
            rule("shared-write", "group", "staff", "drive/shared", ["write"], "allow", True),
        ],
    },
    # Kim's direct allow on Q4 loses to a deny on the whole ledger for auditors, a group that nests finance.
    "004": {
        "users": ["kim", "lee", "max"],
        "actions": ["approve", "view"],
        "groups": [group("finance", ["kim"]), group("auditors", ["lee"], ["finance"]), group("interns", ["max"])],
        "resources": [res("ledger"), res("ledger/q3", "ledger"), res("ledger/q4", "ledger")],
        "rules": [
            rule("view-all", "group", "auditors", "ledger", ["view"], "allow", True),
            rule("kim-approve-q4", "user", "kim", "ledger/q4", ["approve"], "allow"),
            rule("auditor-no-approve", "group", "auditors", "ledger", ["approve"], "deny", True),
            rule("intern-view", "group", "interns", "ledger", ["view"], "allow"),
            rule("max-q4", "user", "max", "ledger/q4", ["approve", "view"], "allow"),
        ],
    },
    # A new project before anything exists: only people and groups, nested three deep, one ID capitalised.
    "005": {
        "users": ["nia", "oscar", "pat", "quinn"],
        "actions": ["read", "write"],
        "groups": [
            group("everyone", ["pat"], ["design-team"]),
            group("design-team", ["oscar"], ["Leads"]),
            group("Leads", ["nia"]),
            group("reviewers", ["quinn"], ["reviewers"]),
        ],
        "resources": [],
        "rules": [],
    },
}


def evaluate(data, mistake=None):
    """The two files' rows for ``data``, made with ``mistake`` (None for the skill's rules)."""
    inherit_default = mistake != "inherit-default-false"
    propagate_default = mistake == "propagate-default-true"
    users = data["users"]
    groups = data["groups"]
    resources = {item["resource_id"]: (item.get("parent_id"), item.get("inherit", inherit_default)) for item in data["resources"]}
    rules = [dict(item, propagate=item.get("propagate", propagate_default)) for item in data["rules"]]
    if mistake == "all-propagate":
        rules = [dict(item, propagate=True) for item in rules]

    nested_in = {item["group_id"]: set() for item in groups}  # group -> groups that nest it
    for item in groups:
        for inner in item.get("member_groups", []):
            nested_in[inner].add(item["group_id"])
    if mistake == "reversed-nesting":
        nested_in = {item["group_id"]: set(item.get("member_groups", [])) for item in groups}
    member = {}
    for user in users:
        reached = set()
        todo = [item["group_id"] for item in groups if user in item["member_users"]]
        while todo:
            gid = todo.pop()
            if gid not in reached:
                reached.add(gid)
                if mistake != "not-transitive":
                    todo.extend(nested_in[gid])
        member[user] = reached

    def applies(rule_item, rid):
        """The distance from rid up to the rule's resource if the rule reaches rid, else None."""
        if rule_item["resource_id"] == rid:
            return 0
        if not rule_item["propagate"]:
            return None
        current, steps = rid, 0
        while True:
            parent, inherits = resources[current]
            if parent is None:
                return None
            if not inherits and not (mistake == "skip-descendant-flag" and steps == 0):
                return None
            steps += 1
            current = parent
            if current == rule_item["resource_id"]:
                if mistake == "one-level" and steps > 1:
                    return None
                if mistake == "blocker-blocks-own" and not resources[current][1] and resources[current][0] is not None:
                    return None
                return steps

    def key(text):
        return text.casefold() if mistake == "casefold-sort" else text

    def ordered(values):
        return sorted(values, key=key)

    memberships = [["user", "groups"]] + [[user, ";".join(ordered(member[user]))] for user in ordered(users)]
    decisions = [["user", "resource", "action", "allowed", "reason", "allow_rules", "deny_rules"]]
    for user in ordered(users):
        for rid in ordered(resources):
            for action in ordered(data["actions"]):
                found = {"allow": {}, "deny": {}}
                for rule_item in rules:
                    who = rule_item["principal_id"] == user if rule_item["principal_type"] == "user" else rule_item["principal_id"] in member[user]
                    distance = applies(rule_item, rid)
                    if who and distance is not None and action in rule_item["actions"]:
                        found[rule_item["effect"]][rule_item["rule_id"]] = (distance, rule_item["principal_type"])
                allow, deny = found["allow"], found["deny"]
                if mistake == "user-allow-wins" and deny and any(kind == "user" for _, kind in allow.values()) and all(kind == "group" for _, kind in deny.values()):
                    deny = {}
                if mistake == "closer-wins" and allow and deny and min(d for d, _ in allow.values()) < min(d for d, _ in deny.values()):
                    deny = {}
                reason = "explicit-deny" if deny else "allow" if allow else "default-deny"
                shown_allow = {} if mistake == "drop-overridden" and deny else allow
                decisions.append([user, rid, action, "true" if reason == "allow" else "false", reason, ";".join(ordered(shown_allow)), ";".join(ordered(deny))])
    return {"memberships.csv": acl.table(memberships), "decisions.csv": acl.table(decisions)}


MISTAKES = [
    "not-transitive",
    "reversed-nesting",
    "skip-descendant-flag",
    "blocker-blocks-own",
    "all-propagate",
    "one-level",
    "user-allow-wins",
    "closer-wins",
    "drop-overridden",
    "inherit-default-false",
    "propagate-default-true",
    "casefold-sort",
]

for case, data in CASES.items():
    if case == "005":  # its message gives the policy (verifier_005's POLICY): nothing exists yet to export
        continue
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "policy.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

for case, data in CASES.items():
    assert evaluate(data) == acl.expected(case, data), f"case {case}: my evaluator disagrees with the student's"
for mistake in MISTAKES:
    hits = [case for case, data in CASES.items() if evaluate(data, mistake) != acl.expected(case, data)]
    assert hits, f"no case catches {mistake}"
    print(f"{mistake:24} caught by {', '.join(hits)}")
