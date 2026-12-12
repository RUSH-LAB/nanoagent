---
name: deduplicate-contacts
description: Find groups of duplicate contacts in a contacts export (vCard or CSV) by matching email addresses and phone numbers.
---

# Find duplicate contacts

The person gives a contacts export: a vCard file (`.vcf`, as phones and Mac or iCloud Contacts write it) or a CSV from Outlook or Google Contacts. Leave the export as it is.

A contact's position is its place in the file, counting from 1: the first `BEGIN:VCARD` card, or the first data row after a CSV's header.

## What each export holds

A contact can have several email addresses and several phone numbers, and every one of them counts.

- **vCard**: each card's name is its `FN` line. Its emails are all its `EMAIL` lines and its phones all its `TEL` lines; the value is everything after the line's first colon.
- **Outlook CSV**: the name is `First Name`, `Middle Name` and `Last Name`, leaving out the empty ones, joined by a space. The emails are `E-mail Address`, `E-mail 2 Address` and `E-mail 3 Address`. The phones are the contact's own numbers: `Primary Phone`, `Home Phone`, `Home Phone 2`, `Mobile Phone`, `Business Phone`, `Business Phone 2`, `Car Phone` and `Other Phone`. Every other number column is left out: `Company Main Phone` and `Assistant's Phone` are lines other people share, and the fax, pager, callback, ISDN, radio, telex and TTY/TDD columns are not ones anybody calls the person on.
- **Google CSV**: the name is the `Name` column. The emails are every `E-mail N - Value` column and the phones every `Phone N - Value` column. Google puts several values of one kind in one cell, separated by ` ::: `; each is a value of its own.

## Matching

Compare normalized values only.

- **Email**: remove spaces around it and lowercase the whole address.
- **Phone**: read it with the `phonenumbers` package (Google's libphonenumber for Python), which is installed in your Python. A number written without a country code belongs to the country the person lives in (for a company's export, the country of the office the contacts belong to); people say where they are, or it is plain from what they tell you. Parse with that country's two-letter region code as the default region, `phonenumbers.parse(number, "US")` for someone in the United States, and compare the numbers in E.164 form, `phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)`. So `+1 212 555 0199`, `1-212-555-0199` and `(212) 555-0199` for someone in New York are all `+12125550199`, and `07911 123456` for someone in the UK is the same number as `+44 7911 123456`. A number written with a country code, or with the international dialling prefix of the person's country (`011` from North America, `00` from the UK), keeps its own country.
- A number that `phonenumbers.parse` cannot read, or that `phonenumbers.is_valid_number` says is not a valid number (a placeholder such as `000-000-0000`, a number missing digits), matches nothing.
- A missing or empty value never matches anything, not even another empty value.

Two contacts match when any of the one's normalized emails equals any of the other's, or any of the one's phones equals any of the other's. Names never count, however alike: two contacts called the same are duplicates only if an email or a phone joins them.

Matching chains: if one contact matches a second and the second matches a third, all three are one group, even when the first and third share nothing. A group is every contact joined this way, and only groups of two or more contacts count.

## Output format

End your reply with `<answer>`, then the lines below, then `</answer>`, each on a line of its own.

One line per group, in order of the group's first position: `Group: ` and its contacts in position order, each as its position, a space and its name, separated by `, `, as in `Group: 1 Maria Lopez, 4 M. Lopez`. Then `Total: ` and the number of contacts in all the groups together (`Total: 0` and no group lines when there are no duplicates).
