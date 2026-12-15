---
name: check-early-refills
description: Mark each row of a dispensing log as a first fill, an allowed refill, a too-soon refill, or unusable under the clinic's days-supply rule.
---

# Early refills in a dispensing log

The clinic exports a dispensing log and wants each fill marked. A refill is too soon when it goes out before the previous fill's supply has run down to the clinic's early window. Work from the file only.

## The log

The first row is a header. The columns that matter are `Patient`, `Drug`, `Filled`, and `Days Supply`. Any other column, including a quantity, is ignored. `Filled` is a month, day, and year separated by slashes, the month and day as one or two digits and the year as four (`3/1/2026`). `Days Supply` is a whole number of days, one or more digits, at least 1.

A row is **unusable** when the date is missing or not a real calendar date, or the days supply is blank, zero, negative, or not a whole number. An unusable row is reported and then ignored. It does not start or move a clock.

The same patient is one person after trimming the name and ignoring case. The same drug is one drug after the same treatment of its name. A space left inside the name still counts, so `10 mg` and `10mg` are different drugs.

## The clock

Take each patient and drug on its own. Put its usable fills in date order, and when two fall on the same date keep the one that appears first in the file. The earliest is the **first** fill. Its due date is that fill date plus its days supply.

Every later usable fill is compared with the due date already on the clock. The early window comes from the usable fill just before it, whether or not that fill was itself too soon: a quarter of that fill's days supply, rounded down, or a tenth when that fill is schedule II, also rounded down. The fill is **too soon** when its date is strictly before the due date minus that many days. The day it becomes eligible is allowed. A too-soon fill leaves the due date where it is.

An allowed fill is **ok**. Its new due date is the later of the old due date and this fill's date, plus this fill's days supply.

A fill is schedule II when a whole word of the drug name is one of: amphetamine, dextroamphetamine, fentanyl, hydrocodone, hydromorphone, lisdexamfetamine, methadone, methylphenidate, morphine, oxycodone, oxymorphone. Split the name on anything that is not a letter, and ignore case. `oxycodone-acetaminophen` is schedule II. `hydroxychloroquine` is not.

## Output format

Explain briefly, then end the reply with `<answer>` on a line of its own, then one line per data row in file order, then `</answer>` on a line of its own. Each line is the row's place in the log, counting the first data row as 1, a space, and `first`, `ok`, `too soon`, or `unusable`. When the log has no data rows, the only line is `none`. When the header is missing one of the four columns, the only line is `unusable`.

```
<answer>
1 first
2 too soon
3 ok
</answer>
```
