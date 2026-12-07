---
name: evaluate-access
description: Work out every user's groups and the allow or deny decision for every user, resource and action of an access policy, saved as memberships.csv and decisions.csv.
---

# Evaluate an access policy

## Reading the policy

A policy export is a JSON object with:

- `users`: every user ID, and `actions`: every action that exists.
- `groups`: each with `group_id`, `member_users` (users listed in it) and `member_groups` (groups nested inside it, whose members are therefore members of it too).
- `resources`: each with `resource_id`, `parent_id` (`null` or missing for a top-level resource) and `inherit`. A resource without `inherit` inherits.
- `rules`: each with `rule_id`, `principal_type` (`user` or `group`), `principal_id`, `resource_id`, `actions`, `effect` (`allow` or `deny`) and `propagate`. A rule without `propagate` does not propagate.

A list that is missing is empty. IDs are case-sensitive and copied exactly. When nothing has been exported yet, the request gives the users, actions and groups in words instead; read them the same way.

## Groups

A group contains its listed users and, transitively, every member of the groups nested inside it: if `staff` nests `engineers`, every engineer is in `staff`, but no `staff` user becomes an engineer. Groups may nest in a cycle; that is fine, but a cycle alone gives nobody membership. Only listed users are members, and each is in every group that contains, directly or through nesting, a group they are listed in.

## Which rules apply where

- A rule always applies to its own resource, whatever its `propagate` flag or the resource's `inherit` flag.
- A propagating rule also applies to the descendants of its resource, but only while every resource on the way down inherits, from the child of the rule's resource to the descendant itself. A resource that does not inherit blocks every rule from above it, yet its own propagating rules still flow to its inheriting children.
- Rules never flow up or sideways. A rule matches its named user, or every member of its named group, and only for the actions it lists: there are no wildcards and no implied actions (`write` does not give `read`).

## Decisions

For every user, resource and action, collect every matching allow rule and every matching deny rule, keeping allows that a deny overrides.

- Any matching deny: not allowed, reason `explicit-deny`. A deny beats every allow, even an allow naming the user directly or attached closer to the resource.
- Otherwise any matching allow: allowed, reason `allow`.
- Otherwise: not allowed, reason `default-deny`.

## Output format

Save two CSV files in the working folder, comma-separated with a header row. Every sort is plain case-sensitive character order (uppercase before lowercase).

`memberships.csv` has the columns `user,groups`: one row per user, sorted by user; `groups` holds every group the user is in, sorted and joined by `;`, empty if none.

`decisions.csv` has the columns `user,resource,action,allowed,reason,allow_rules,deny_rules`: one row for every user, resource and action, sorted by user, then resource, then action. `allowed` is `true` or `false`; `allow_rules` and `deny_rules` hold the matching rule IDs, sorted and joined by `;`, empty if none.

With no resources or no actions, `decisions.csv` holds only its header, and `memberships.csv` still lists every user.
