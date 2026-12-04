---
name: deduplicate-contacts
description: Finds groups of contact records that share a normalized email or phone number. Use it when duplicate contacts must be grouped by matching email or phone.
---

# Deduplicate contacts

## Job

You are given a list of contacts in original order. For each contact, identify the email address and the phone number provided for that contact. Group contacts together when their normalized email addresses match or their normalized phone numbers match. Matching is transitive, so a chain of matches joins the whole chain into one group. Contact names must never be used. Only groups with at least two contacts are included.

## Normalization

For each contact's email address:

- Remove leading and trailing whitespace, then lowercase the entire value.
- If the email address is missing, null, or becomes empty after normalization, it has no matching value.
- Two empty normalized email addresses do not match each other.

For each contact's phone number:

- Keep only ASCII digits (0-9); remove every other character.
- If the phone number is missing, null, or becomes empty after normalization, it has no matching value.
- Two empty normalized phone numbers do not match each other.

## Matching

Two contacts match when:

- both have non-empty normalized email addresses and those normalized values are equal, or
- both have non-empty normalized phone numbers and those normalized values are equal.

Matching is transitive across any combination of email and phone links: if one contact shares an email with a second, and the second shares a phone with a third, all three belong to the same group even if the first and third share no direct value. Names and any other details are ignored.

## Grouping and ordering

Use zero-based original indices. The first contact in the original list is index 0, the next is index 1, and so on.

For each group that contains at least two contacts:

- Include every contact connected by any chain of matching email or phone values.
- Sort that group's indices in ascending order.

Sort the groups by the smallest index in each group. Because groups are built by transitive matching, every contact appears in at most one group.

If there are no groups of two or more contacts, the groups are empty and the total count is zero.

## Total count

The total count is the number of distinct original contacts that appear in any produced group. Since groups are disjoint, this is the sum of the group sizes.

## Computation

Use the contact data from the message. You may use a shell, Python, or any other available tool to work out the grouping. Do not alter the original contact records; leave them unchanged and identify the indices described above.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "duplicate_groups": [
    [
      <a whole number: integer>
    ]
  ],
  "duplicate_count": <a whole number: total number of contacts participating in duplicate groups, counting every group member>
}
```

Its fields:

- `duplicate_groups` (list): Duplicate groups containing original zero-based contact indices. Groups and indices are sorted ascending. Only groups containing at least two contacts are returned
- `duplicate_count` (whole number): Total number of contacts participating in duplicate groups, counting every group member
