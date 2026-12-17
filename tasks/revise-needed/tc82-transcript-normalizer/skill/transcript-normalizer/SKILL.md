---
name: transcript-normalizer
description: Merge transcript and chat exports (Zoom, WhatsApp, Discord, field transcripts) into one chronological corpus in UTC, with every speaker under their study ID from a roster.
---

# Merge transcripts and chats into one timeline

The person has a folder of exports from one study: Zoom transcripts, WhatsApp group chats, Discord channel exports and the lab's own field transcripts, in any mix, with the study roster `speakers.csv`. They want everything merged into one clean timeline, every turn under the speaker's study ID and every time in UTC. Read every file in the folder and leave every one of them as it is.

## The roster

`speakers.csv` has a header and the columns `speaker_id`, `alias`, `platform` and `notes`. Each row says that a name as it shows up in an export (`alias`) is the study participant or researcher `speaker_id`. `platform` is `zoom`, `whatsapp`, `discord` or `field`, and the row then holds only in exports of that kind; a blank `platform` holds in every export. `notes` is for people and plays no part.

To find a turn's speaker, compare its name with the aliases ignoring case and spaces at either end. A row for the export's own platform wins over a blank-platform row with the same alias. A name that matches no row is someone outside the study (a bot, a visitor, an unidentified voice): their turns are left out.

## The exports

Tell the kind of each file other than `speakers.csv` from its name: `.vtt` is a Zoom transcript, `.csv` a Discord export, a `.txt` whose name starts with `WhatsApp Chat` a WhatsApp export, and any other `.txt` a field transcript. Each turn has a speaker name, a time and its text; times end up in UTC with any fraction of a second dropped, never rounded (`19:05:16.950` is `19:05:16`).

**Zoom transcripts** are WebVTT. Zoom names the file after the moment the recording started, in UTC: `GMT20260314-190512_Recording.transcript.vtt` started at 2026-03-14 19:05:12 UTC. After the `WEBVTT` line, cues are separated by blank lines. A cue is an optional number line, a timing line `HH:MM:SS.mmm --> HH:MM:SS.mmm` and one or more lines of text; the turn's time is the recording start plus the cue's start. The first text line reads `Name: text`: the speaker is what comes before the first `: `. A cue with no `: ` on its first text line is unattributed and left out, and so is a cue whose timing line is missing or damaged (anything but two times in that exact form).

**WhatsApp exports** come from an Android phone. A message starts on a line like `3/14/26, 3:08 PM - Tasha Greene: text`: month/day/two-digit year, a 12-hour clock time with `AM` or `PM` (12:xx AM is just after midnight, 12:xx PM just after noon), ` - `, the sender and `: `. A line that does not start with such a date and time continues the message above it. A dated line with no `Name: ` after the dash is a WhatsApp notice (encryption, someone added or leaving) and not a turn, and a message whose text is `<Media omitted>` is not a turn either. The times are the phone's local time to the minute, so the seconds are `00`; the person tells you where the phone's clock was set, and you convert with that place's rules on that date, daylight saving included (Python's `zoneinfo` knows them; `tzdata` is installed).

**Discord exports** are DiscordChatExporter CSVs with the header `AuthorID,Author,Date,Content,Attachments,Reactions`, one message per row. The speaker is `Author`, the text `Content` and the time `Date`, an ISO 8601 time with its UTC offset such as `2026-03-14T15:07:00.512-04:00`. A row whose `Date` is not in that form is damaged and left out. A message with no text (an attachment alone) is not a turn.

**Field transcripts** are typed up by the lab from audio recorders. Lines starting with `#` are the header, and one of them reads `# Started: 2026-04-09 16:30:00 -05:00`, the recorder's start in local time with its UTC offset. Blank lines are nothing. Every other line is one turn, `[HH:MM:SS] ALIAS: text`, its stamp the time since the recorder started. A line that does not read that way (a transcriber's note, a stamp typed wrong, a missing alias) is damaged and left out.

## Merging

Clean every turn's text: lines of one turn are joined with a space, every run of whitespace becomes one space, and spaces at either end go. A turn with no text left is left out. Keep the text otherwise exactly as written, case, punctuation and emoji included.

Put all the turns of all files in one order: by UTC time, then turns at the same second by file name, compared as plain text character by character (so `Z` comes before `a` and a space before `.`), then by their position in the file.

Exports overlap: the same chat exported twice, two phones in one group. Going through the merged order, a turn with the same speaker ID, the same UTC time and the same cleaned text as a turn already kept is a duplicate and left out, so the first of them stays.

## Output format

Save the timeline as `merged.jsonl` in the folder, one line per kept turn in the merged order and nothing else. Each line is a JSON object with exactly these keys:

- `time`: the UTC time as `YYYY-MM-DDTHH:MM:SSZ`, e.g. `2026-03-14T19:05:16Z`;
- `speaker`: the speaker's `speaker_id` from the roster;
- `source`: the name of the file the turn came from;
- `text`: the cleaned text.

For example `{"time": "2026-03-14T19:05:16Z", "speaker": "R01", "source": "GMT20260314-190512_Recording.transcript.vtt", "text": "Alright, we recording now."}`. Every other file in the folder stays exactly as it was.
