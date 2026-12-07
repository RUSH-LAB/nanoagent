---
name: deduplicate-contacts
description: Find groups of duplicate contacts in a contacts export (vCard or CSV) by matching email addresses and phone numbers.
---

# Find duplicate contacts

The person gives a contacts export: a vCard file (`.vcf`, as phones and Mac or iCloud Contacts write it) or a CSV from Outlook or Google Contacts. Each contact has a name and at most one email address and one phone number. Leave the export as it is.

A contact's position is its place in the file, counting from 1: the first `BEGIN:VCARD` card, or the first data row after a CSV's header. Its name is the vCard's `FN` line, or in a CSV its full name (`Name`, or `First Name` and `Last Name` joined by a space).

## Matching

Compare normalized values only:

- **Email**: remove spaces around it and lowercase the whole address.
- **Phone**: keep only the digits 0 to 9 and drop everything else, including `+`, spaces, brackets and dashes. Nothing else changes: no country codes added or removed, so `+1 212 555 0199` (12125550199) and `212-555-0199` (2125550199) are different numbers.
- A missing value, or one that is empty after normalizing, never matches anything, not even another empty value.

Two contacts match when their normalized emails are equal or their normalized phones are equal. Names never count, however alike: two contacts called the same are duplicates only if an email or a phone joins them.

Matching chains: if one contact matches a second and the second matches a third, all three are one group, even when the first and third share nothing. A group is every contact joined this way, and only groups of two or more contacts count.

## Output format

End your reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own.

One line per group, in order of the group's first position: `Group: ` and its contacts in position order, each as its position, a space and its name, separated by `, `, as in `Group: 1 Maria Lopez, 4 M. Lopez`. Then `Total: ` and the number of contacts in all the groups together (`Total: 0` and no group lines when there are no duplicates).
