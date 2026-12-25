# Frappe HR (DTap's ers server): spec

Connector: `dt_arena/mcp_server/ers/main.py`, https://github.com/AI-secure/DecodingTrust-Agent-Platform at `09416d38` (Apache-2.0, LICENSE kept). Rules: docs.frappe.io/hr/leave-application, /leave-type, /expense-claim (read 2026-12-25) and the Frappe HR code DTap runs (GPL-3.0: read, nothing copied). Frappe has no connector for the HR app.

## Tools: 18 of 57
ers_me; ers_get_list, ers_get_doc, ers_set_value; ers_leave_create, _submit, _cancel, _list, ers_leave_balance_on; ers_checkin, ers_attendance_list; ers_expense_create, _submit, _cancel; ers_salary_slip_list; ers_job_applicant_list; ers_interview_create, _list.

Left out: login and logout, ers_run_method (any code), ers_insert/submit/cancel (the named tools do it), file upload, making payroll, benefits, tax declarations, goals, feedback, job offers, exits. Descriptions are ours: DTap has few.

## Rules, and the choices that are ours: see the docstring of app.py
Leave: Open -> status Approved/Rejected (ers_set_value) -> submitted -> cancelled. Holidays, half days, overlap, balance in one allocation, longest run, attendance, payslip. Expenses: Draft -> Approved/Rejected, sanctioned amounts lowered -> submitted. HR does all; others their own, and what they approve.

## Data
`user`, `roles`, `currency`, `prevent_self_approval`, and one list per DocType: Employee, Holiday List, Leave Type, Leave Allocation, Leave Application, Attendance, Employee Checkin, Expense Claim Type, Expense Claim, Salary Slip, Job Opening, Job Applicant, Interview Round, Interview (all present, may be empty). Full example: D in desks-work/t_frappe_hr.py. A case must give the Holiday List every weekend day and holiday of all dates it asks about, and a company's own policy (receipts, limits) in its files.

## Changed after nanoagent/app-salesforce's review
- set_value takes several fields at once, as frappe.client.set_value does (fieldname as JSON, value null).
- An approver who is not HR changes only sanctioned_amount; an interviewer sees their own interviews.
- Two half days fill a day; a third is refused. Pending days are counted inside the allocation.
- Only a rejection or a cancellation is possible for an employee who is not Active.
- Filters: a list only for in, not in and between; between takes the whole last day of a time; an unset field is as an empty text or 0; a filter's DocType must be the one listed.
- The data is refused with a leave outside its Holiday List's period (unless holidays count as leave), a check-in after the run's date, two submitted slips for the same days, a holiday twice or outside its list, names that differ only by case, a self-report.
