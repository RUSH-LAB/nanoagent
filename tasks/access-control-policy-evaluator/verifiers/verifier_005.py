"""Use case 005 of access-control-policy-evaluator: memberships.csv and decisions.csv computed from the policy its
message gives (nothing exists yet to export)."""

from acl import check_files, expected

# What the message says: the users, the actions and the groups, with no resources and no rules.
POLICY = {
    "users": ["hannah", "ravi", "sofia", "theo"],
    "actions": ["read", "write"],
    "groups": [
        {"group_id": "everyone", "member_users": ["sofia"], "member_groups": ["design-team"]},
        {"group_id": "design-team", "member_users": ["ravi"], "member_groups": ["Leads"]},
        {"group_id": "Leads", "member_users": ["hannah"]},
        {"group_id": "reviewers", "member_users": ["theo"], "member_groups": ["reviewers"]},
    ],
    "resources": [],
    "rules": [],
}
EXPECTED = expected("005", POLICY)


def check(run):
    return check_files(run, EXPECTED)
