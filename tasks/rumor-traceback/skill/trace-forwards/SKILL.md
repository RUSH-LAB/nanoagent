---
name: trace-forwards
description: Work out what a forwarded notice first said in someone's exported group chats, and who changed its wording along the way.
---

# Tracing a forwarded notice

Someone's group chats are passing around a notice, and the copies no longer agree. Your job is to find what it first
said and every way it was changed, from the chats they exported. Read every chat: a notice travels from one group to
another, so the first copy, or the first copy of a change, is often not in the busiest one.

The exports write each date as month/day/year.

## What counts as a copy

- A copy is a message that is the notice itself: the same notice, word for word or with some words changed, added or
  left out. Most of its words are still the notice's words.
- A message in which someone talks about the notice is not a copy. That includes a reply that repeats it inside
  quotation marks to ask about it or argue with it, and a message that only summarises it in other words. Quoting a
  wrong version is not passing it on.
- Other notices and other forwards in the chats are not part of this.

## Versions

- Two copies have the same version when they have the same words and numbers in the same order. Capitals,
  punctuation, spacing, line breaks and emoji make no difference.
- The original is the version of the earliest copy in any of the chats. Do not go by which one sounds most sensible or
  which one most people sent.
- Number the versions 1, 2, 3 and so on by when each was first sent. A version is credited to the person who first
  sent it, at that time, however many people send it later. Sending an earlier version again, even to correct a wrong
  one, does not make a new version.
- Each later version was made from one earlier version: the one it differs from by the fewest words, counting every
  word added, removed or swapped for another as one. If two are equally close, take the one with the lower number.

## How to report

Tell the person in plain words what the notice first said and what each change did. Then give the list below.

## Output format

End your reply with `<answer>`, then one line per version in number order, then `</answer>`, each tag on a line of its
own. Each line has five parts separated by ` | `:

`number | name | date and time | original or from N | wording`

- `name` is the sender's name exactly as the chat export shows it.
- `date and time` is when that person sent it, as `YYYY-MM-DD HH:MM` on a 24-hour clock.
- The fourth part is `original` for version 1, and for every other version `from N`, where N is the number of the
  version it was made from.
- `wording` is the whole notice as first sent in that version, on one line. Capitals, punctuation and emoji may differ;
  the words and numbers may not.

For example:

<answer>
1 | Asha Rao | 2026-03-02 08:15 | original | The library is closed on Friday for painting.
2 | Tom | 2026-03-02 13:40 | from 1 | The library is closed on Monday for painting.
</answer>
