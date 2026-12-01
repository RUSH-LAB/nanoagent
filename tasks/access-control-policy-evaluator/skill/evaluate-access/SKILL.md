---
name: evaluate-access
description: Evaluates an access-control policy to list group memberships and every user-resource-action decision with matching rule IDs. Use when asked who can access what.
---

# Evaluate access

## Job

Determine, for every user, resource, and action in the supplied access-control policy, whether access is allowed or denied, and list every matching allow and deny rule. Also determine each user's complete group memberships. Work from the supplied policy only; all needed data is inline. You may use a shell or Python to compute the result.

## IDs and sorting

- Treat IDs as case-sensitive and copy them exactly.
- Sort IDs in lexicographic code-point order. Do not normalize, case-fold, or ignore whitespace.

## Group membership

- Start from explicit user memberships in groups.
- A group also contains every user who is an effective member of any group it directly contains, transitively.
- Use the least fixed point: keep adding members until no new members appear.
- Group cycles are legal; a cycle alone creates no members.
- A user can belong to many groups; each effective group is listed once.

## Rule matching

- A rule names either one user or one group.
  - For a named user, it matches that user.
  - For a named group, it matches every effective member of that group.
- It applies only to the exact actions listed. There are no implied actions, ownership rights, or wildcard expansion.
- A rule always applies to the resource it names, whether or not it propagates and whether or not that resource inherits.
- If a rule is marked to propagate, it also applies to descendants of that resource, but only along paths where every edge from the rule's resource to the descendant is marked as inheriting.
- A resource marked as not inheriting blocks ancestor rules from passing through it, but rules that start on that resource and propagate can still flow to inheriting descendants.
- Permissions never flow upward or sideways.

## Decisions and precedence

- For each user/resource/action triple, gather every matching allow rule and every matching deny rule.
- Include all matches, even if an allow is overridden by a deny.
- Any matching deny overrides all matching allows. This includes a direct allow for the user being overridden by a deny inherited through a group.
- If no rule matches, access is denied by default.
- Decision result:
  - if any deny matches: denied, explicit-deny;
  - otherwise, if any allow matches: allowed, allow;
  - otherwise: denied, default-deny, with no rule IDs.

## Required results

- Memberships: one entry per user, sorted by the user's ID. Each entry lists the user's effective groups, sorted and deduplicated. Users in no groups still appear.
- Decisions: one entry for every user/resource/action triple, sorted by user's ID, then resource's ID, then action. Include denied entries and overridden allows. Each entry lists every matching allow-rule ID and deny-rule ID, sorted and deduplicated.
- If any dimension is empty, there are no decision entries, but memberships still includes every user.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "memberships": [
    {
      "user_id": "<string>",
      "group_ids": [
        "<string>"
      ]
    }
  ],
  "decisions": [
    {
      "user_id": "<string>",
      "resource_id": "<string>",
      "action": "<string>",
      "allowed": <true or false: boolean>,
      "reason": "<one of allow, explicit-deny, default-deny>",
      "allow_rule_ids": [
        "<string>"
      ],
      "deny_rule_ids": [
        "<string>"
      ]
    }
  ]
}
```

Its fields:

- `memberships` (list): Exactly one row per user, sorted by user_id
  - `user_id` (text)
  - `group_ids` (list): All direct and transitive groups, sorted and deduplicated
- `decisions` (list): Every user/resource/action triple, sorted by (user_id, resource_id, action)
  - `user_id` (text)
  - `resource_id` (text)
  - `action` (text)
  - `allowed` (true or false)
  - `reason` (one of `allow`, `explicit-deny`, `default-deny`)
  - `allow_rule_ids` (list): Every matching allow rule, even when overridden; sorted and unique
  - `deny_rule_ids` (list): Every matching deny rule; sorted and unique
