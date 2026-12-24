---
name: link-facilities
description: Link each record of an incoming facility feed (licensing, survey or roster export) to the facility master by CCN or by the prepared match keys, abstaining when the match is not unique.
---

# Link an incoming facility feed to the facility master

An analyst attaches the facility master export and an incoming feed of facilities (from a licensing board, a survey, an ombudsman) and wants each feed record linked to one master facility, or left unlinked when that can't be done with confidence.

## The exports

Both have the same columns after their own id (`Facility ID` in the master, `Record ID` in the feed): `CCN` (the facility's CMS Certification Number, blank when not known), `Facility Name`, `Street Address`, `City`, `ZIP`, and two match keys, `Name Key` and `Address Key`, which the team's key-prep step adds to the master and to every feed before it is linked. The keys are already normalised (lower case, punctuation removed, street words shortened, known aliases resolved). Compare the keys exactly as written; never compare the raw names and addresses, which are spelled differently from one source to the next, and never fuzzy-match.

## The rule, per feed record

1. **CCN given.** Link to the master facility with that exact CCN. The CCN decides alone: when no master facility has it, the record is unmatched, even if its name and address match one. Never fall back to the keys, and never let the keys overrule the CCN.
2. **No CCN.** Match on the name key, the address key and the ZIP together, all three equal. If any of the three is blank in the record, it is unmatched; don't match on the ones that are there.
3. **Unique or nothing.** Exactly one master facility matched: link it. Several (two campuses sharing a CCN, a facility listed twice in the master): ambiguous, never the first of them. None: unmatched.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, then one line per feed record, in order of record id, holding the record id, a space and the master facility id it links to, or `ambiguous`, or `unmatched` (for example `R001 F0101`, `R003 ambiguous`), then `</answer>` on a line of its own.
