---
name: link-past-incident
description: Find the past incident whose notes most closely repeat a new incident's, from the team's incident history export, so the responder can see how it was fixed.
---

# Linking a new incident to the closest past one

An on-call engineer pastes a new incident's notes and attaches the incident history export. Find the past incident whose notes are closest to the new notes, so they can read its resolution.

## The history

The export is JSON Lines, one past incident per line, with the keys `id`, `service`, `summary` (the incident's notes) and `resolution` (how it was fixed).

## How close is close

Compare **runs of three words**, never single words. Many unrelated incidents share the same vocabulary (hosts, regions, symptoms), so shared words alone mean little. What counts is the same phrases in the same order.

1. **Words.** Lowercase the text and take every run of letters and digits as a word, so punctuation and hyphens split words (`cache-27` is `cache` and `27`).
2. **Phrases.** A text's phrases are the set of every three consecutive words joined by single spaces. A text of only one or two words is a single phrase of all its words.
3. **Similarity** is the Jaccard index of the two phrase sets: the number of phrases they share divided by the number of distinct phrases in either. A past ticket that contains the new notes plus a lot more is therefore less similar than one that matches them closely.
4. Compute the similarity between the new notes and the summary of every past incident in the export. **The closest** is the past incident with the highest similarity. If several share the highest value exactly, for example the same notes filed twice, name all of them.

The service field is not part of the comparison. Use only the summaries. Compute this with a short script rather than by eye.

## Output format

Explain briefly, including how the closest incident was resolved. Then end the reply with `<answer>`, one `Match: <id>` line for each closest past incident, and `</answer>`, each on a line of its own. For example:

```
<answer>
Match: INC-00042
</answer>
```
