---
name: evaluate-access
description: Work out every user's group memberships and allow/deny decision for every resource and action of an access-control policy, saved as memberships.csv and decisions.csv.
---

# Evaluate an access policy

A policy has users, actions, groups, resources (each with an optional parent and an inherit flag) and rules (each names one user or one group, a resource, a list of actions, allow or deny, and whether it propagates). If nothing is said about inheriting, a resource inherits; if nothing is said about propagating, a rule does not propagate.

## Groups

A group contains its listed users and, transitively, every member of the groups nested inside it. Groups can nest in a cycle; that is fine, but a cycle alone gives nobody membership: only listed users are members, and they reach every group that (directly or through nesting) contains a group they are in.

## Which rules apply where

- A rule always applies to its own resource, whatever its propagate or inherit flags.
- A propagating rule also applies to descendants of its resource, but only while every resource on the way down, from the child of the rule's resource to the descendant itself, inherits. A resource that does not inherit blocks every rule from above, yet its own propagating rules still flow to its inheriting children.
- Rules never flow up or sideways. A rule matches its named user, or every effective member of its named group, and only for the actions it lists (no wildcards, no implied actions).

## Decisions

For every user, resource and action, collect every matching allow rule and every matching deny rule (keep overridden allows too).

- Any matching deny: not allowed, reason `explicit-deny` (a deny beats every allow, even a direct user allow).
- Otherwise any matching allow: allowed, reason `allow`.
- Otherwise: not allowed, reason `default-deny`.

## The result

Save two CSV files in the working folder. IDs are copied exactly; every sort is plain case-sensitive character order.

`memberships.csv`, one row per user sorted by user, groups joined by `;` in sorted order (empty if none):

```
user,groups
```

`decisions.csv`, one row for every user × resource × action, sorted by user, then resource, then action; `allowed` is `true` or `false`; rule IDs sorted and joined by `;` (empty if none):

```
user,resource,action,allowed,reason,allow_rules,deny_rules
```

With no resources or no actions, `decisions.csv` holds only its header, and `memberships.csv` still lists every user.
