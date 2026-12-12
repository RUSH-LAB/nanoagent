---
name: ca-overtime-payroll
description: Work out each hourly employee's regular, overtime and double-time hours and gross pay for a California pay period from a time clock punch report.
---

# California overtime payroll

A small business in California hands you two exports: the time clock's punch detail report for one pay period and the employee list from their payroll provider. Work out, for each hourly employee, the hours at each pay rate and the gross pay, under California's daily and weekly overtime rules.

## Who is paid

- Join the punches to the employee list by Employee ID.
- Only employees whose Pay Type is Hourly are paid from the time clock. Salaried employees are exempt: leave them out even if they punched in.
- Every hourly employee on the list is reported, including one with no punches in the period (all zeros).

## Hours worked

- Use the punches exactly as recorded, to the minute, with no rounding.
- Each In pairs with the same employee's next Out. The time between an Out and the next In (a meal break, a split shift) is unpaid.
- A **workday** runs from midnight to midnight. A shift that crosses midnight is split there: the hours before midnight belong to the first day, the hours after to the next.
- A **workweek** is seven workdays starting at midnight on the day the business names as the start of its week, or on Sunday if they don't say. The pay period is one or more whole workweeks, given in the report's header.

## Overtime

Work through each workweek on its own, day by day in order:

1. **Daily.** On a workday, the first 8 hours are regular, hours over 8 up to 12 are overtime (1.5×), and hours over 12 are double time (2×).
2. **Weekly.** Only regular hours count toward 40 in a workweek. Once an employee has 40 regular hours in the workweek, every further hour that would have been regular that week is overtime instead. Hours already overtime or double time stay as they are and never count toward the 40.
3. **Seventh day.** If the employee works on all seven days of the workweek (any time at all on each day), the seventh day is paid differently: its first 8 hours are overtime and every hour beyond 8 is double time. The seventh day's hours never count toward the 40. Seven days in a row that span two workweeks don't count.

## Pay

- Gross pay = hourly rate × (regular hours + 1.5 × overtime hours + 2 × double-time hours), worked out exactly from the minutes, then rounded once to the nearest cent, half a cent up.
- The total is the sum of everyone's rounded gross pay.

## Output format

End the reply with the answer between `<answer>` and `</answer>`, each on a line of its own. Inside, one line per hourly employee, in A to Z order of the name written as first name, a space, then last name, exactly as the employee list spells them; then a total line. Hours are written as hours, a colon and two-digit minutes (`41:05`, `0:00`, no leading zero on the hours). Dollars have two decimals and no thousands separator.

```
<answer>
First Last: regular 40:00, overtime 3:10, double time 0:00, gross $833.63
Other Person: regular 0:00, overtime 0:00, double time 0:00, gross $0.00
Total: $833.63
</answer>
```

Nothing else goes inside the answer block.
