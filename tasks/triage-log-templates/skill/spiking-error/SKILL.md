---
name: spiking-error
description: Find the error message template in an application log whose count grew most from the log's first half to its second, by masking variable parts of each line.
---

# Finding the spiking error

The person attaches an application log and asks which error grew the most between the first and second half of it.
Each line is `<timestamp> <LEVEL> <service> <message>`, with the level INFO, WARN or ERROR.

## Halves

Count the lines and divide by two, dropping any remainder: that is the midpoint. The first half is lines 1 to the
midpoint, the second half every line after it. With 999 lines, the first half is lines 1 to 499.

## Templates

Drop the timestamp. Mask the message with these rules, in this order:

1. Every double-quoted string becomes `"<STR>"`: the quotes stay, everything between them is replaced.
2. UUIDs (8-4-4-4-12 hexadecimal characters) become `<UUID>`.
3. IPv4 addresses, with or without a `:port`, become `<IP>`.
4. Hexadecimal numbers starting `0x` become `<HEX>`.
5. Standalone runs of 8 or more hexadecimal characters that contain at least one decimal digit become `<HEX>`.
6. Split on whitespace; every token that still contains a digit becomes `<NUM>`.

Join the tokens with single spaces. The template is the level, the service and the masked message, joined by single
spaces, for example `ERROR auth Token signature invalid for session <UUID> from <IP>`.

## Choosing

Count each template in each half (0 where it does not appear). Of the templates that start with `ERROR `, take the one
whose second-half count minus first-half count is largest; on a tie, the template that sorts first as text. Work it
out with code over the whole file.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, these three lines, then `</answer>` on a
line of its own:

```
<answer>
Template: ERROR auth Token signature invalid for session <UUID> from <IP>
First half: 2
Second half: 31
</answer>
```
