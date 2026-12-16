---
name: update-script
description: Bring an actor's part up to date from the original script and the rehearsal reports, with the line each speech follows.
---

# Bringing an actor's part up to date

An actor's script is out of date. You have the script as it was on the first day of rehearsals and the stage manager's
report from every rehearsal since. Work out the part as it stands after the last report.

## Reading the reports

Read every report, in the order of their numbers, and apply what is under `SCRIPT CHANGES` one line at a time, in the
order written. Nothing anywhere else in a report changes the script, however it is worded: a note that something
might be cut, or was discussed, is only a note.

Speeches are known by their numbers, which never change. The stage manager writes changes these ways:

- `Cut 1.14.` The speech is out.
- `Cut 1.14 to 1.18.` Every speech from the first to the last, as they are ordered at that moment, is out.
- `Restore 1.14.` A speech that was cut is back, where it was, with its latest words and speaker.
- `1.22 now goes to DORA.` Dora says that speech from now on.
- `Change 2.07 to: ...` The speech now has exactly those words.
- `New speech 1.14a after 1.14, DORA: ...` A speech is added directly after the one named, and has that number.
- `Move 2.05 to after 2.11.` The speech is now said directly after 2.11. It stays where it was put, in that scene.
- `Keep the cut of 1.30.` The same as `Cut 1.30.`
- `Tried: ...` Something tried in the room. It changes nothing. It counts only if a later report makes the change
  in one of the ways above.

## Cues

A speech's cue is the last speech before it, in the same scene and as the script now stands, that is said by someone
else. Cut speeches are not there to be cues. An actor's own speeches are skipped over, so two of theirs in a row have
the same cue. When nobody else speaks before it in that scene, it has no cue.

## How to report

Say briefly what changed for the actor, then give the list below: every speech the character now says, in the order
they are now said.

## Output format

End your reply with `<answer>`, then one line per speech, then `</answer>`, each tag on a line of its own. Each line has
four parts separated by ` | `:

`number | cue speaker | cue words | your words`

- `number` is the speech's number, such as `1.22` or `1.14a`.
- `cue speaker` is the name of the character who gives the cue, as the script writes it.
- `cue words` are the last three words of the cue speech (all of them, if it has fewer).
- `your words` is the whole speech as it now stands.

A speech with no cue has `none` as both its cue speaker and its cue words. Capitals and punctuation may differ; the
words may not.

For example:

<answer>
1.1 | none | none | Is anyone there?
1.3 | DORA | down the stairs | Then we had better go and look.
</answer>
