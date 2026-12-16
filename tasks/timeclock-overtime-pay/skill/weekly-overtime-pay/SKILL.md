---
name: weekly-overtime-pay
description: Work out each employee's regular hours, overtime hours and gross pay for a pay period from a time clock export, with punch rounding, meal breaks and weekly overtime.
---

# Hours and pay from the time clock

A manager sends the time clock export for a pay period: one row per shift, with the employee's name, the date the shift started, the clock-in and clock-out times, and usually each person's hourly wage. If the export has no wage column, the manager gives the wages in the message. Work out what each person is owed, the way our payroll does it. Use code for the arithmetic; by hand it is easy to drop a quarter hour.

## Each shift

1. **Round every punch to the nearest quarter hour** (the 7-minute rule). Within each quarter hour, 1 to 7 minutes past rounds down and 8 to 14 minutes past rounds up: 8:07 is 8:00, 8:08 is 8:15, 4:52 PM is 4:45 PM and 4:53 PM is 5:00 PM. Round the in punch and the out punch separately, before anything else.
2. **Shift length** is the rounded out time minus the rounded in time. When the out time is earlier in the day than the in time, the shift ran past midnight and ended the next day. The whole shift counts on the date it started, even the hours after midnight.
3. **Meal break.** A shift longer than 6 hours (after rounding) has an unpaid 30-minute meal break taken off. Exactly 6 hours keeps all 6.
4. **Missing punch.** A shift with no clock-out time is not paid at all until the manager fixes it. Report it instead (see the output format).

## Overtime

Overtime is weekly. Our workweek runs Sunday through Saturday. In each workweek, an employee's first 40 paid hours are regular, and every paid hour beyond 40 in that same workweek is overtime. A pay period can cover two workweeks: work out each workweek on its own and add them up. Never pool the two weeks into one 80-hour threshold, and there is no daily overtime.

## Pay

Gross pay is regular hours times the wage, plus overtime hours times one and a half times the wage. Round only the final gross pay for each person to the cent, half a cent up.

## Output format

Explain briefly, then end your reply with `<answer>` on a line of its own, the answer lines, and `</answer>` on a line of its own.

First, one line per employee in the export, in A to Z order of their name as the export writes it:

```
Dana Whitfield: 38.75 regular, 0.00 overtime, $658.75
```

Hours are written with exactly two decimals and pay as `$` with exactly two decimals and no thousands separators. An employee whose only shifts are missing a punch still gets a line, with zero hours and `$0.00`.

Then one line per shift missing its clock-out, in the export's order, giving the name and the shift's date exactly as the export writes it:

```
Missing punch: Dana Whitfield, 03/14/2026
```

If no shift is missing a punch, there are no such lines.
