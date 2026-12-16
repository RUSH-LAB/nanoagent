---
name: timesheet-invoice
description: Work out what to invoice each client for a period from a Toggl Track time export and the hourly rates the person gives.
---

# Invoicing clients from a Toggl export

Freelancers and small studios track time in Toggl Track and invoice from its "Detailed" report, exported as CSV. Each row is one time entry, with columns such as `User`, `Client`, `Project`, `Description`, `Billable` (`Yes` or `No`), `Start date`, `Start time`, `End date`, `End time`, `Duration` (`HH:MM:SS`) and `Tags` (comma-separated). The person may attach more than one export: use all of them.

## What gets billed

- **The period** is the one the person names. An entry belongs to the day it starts (`Start date`), even if it runs past midnight.
- **Only billable entries**: `Billable` is `Yes`.
- **Courtesy time is free**: an entry tagged `no-charge` is not billed, even when it is billable.
- **Everyone's time counts**: bill the entries of every user in the export, not only the person asking.
- **Rounding**: each entry is billed in 6-minute steps (tenths of an hour), its `Duration` rounded up to the next step. An entry of exactly 12:00 minutes stays 0.2 h, one of 12:01 becomes 0.3 h. Round each entry on its own, never the total.
- **Rates** come from the person's message, in dollars per hour, per client. When they give a project its own rate, that project's entries use it instead of the client's.

A client's amount is the sum, over its billed entries, of the entry's billed hours times its rate. Round each client's amount to the cent (halves up) only at the end.

## Output format

End your reply with `<answer>`, then one line per client with billed time, in A to Z order of the client's name as the export writes it, then a total line, then `</answer>`, each on a line of its own:

```
<answer>
Acme Corp: 12.3 h, $1,168.50
Bright Dental: 4.0 h, $480.00
Total: 16.3 h, $1,648.50
</answer>
```

Hours have one decimal. Amounts have a dollar sign, a comma between thousands and two decimals. The total line adds up the clients' hours and their rounded amounts. A client with no billed time in the period gets no line.
