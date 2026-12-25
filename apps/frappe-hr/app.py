"""Frappe HR, a company's HR system: employees, leave, attendance, expense claims, payslips and interviews.

The tools (connector.json) are 18 of the 57 of dt_arena/mcp_server/ers/main.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform (DTap) at 09416d38 (Apache-2.0, see LICENSE), with its names and arguments.
Frappe has no connector for its HR app (github.com/frappe/mcp is a library). The descriptions are written here, as DTap has few. A failure
is DTap's {"ok": false, "status_code", "error"}, an ordinary result. Left out: logging in, running any method, uploading files, payroll,
benefits, goals, job offers and leaving the company; the doctypes a case may hold are those of DATA.

What Frappe HR does was read on 2026-12-25 in its pages, docs.frappe.io/hr/leave-application, /leave-type and /expense-claim, and in the
code DTap runs, dt_arena/envs/ers/hrms (GPL-3.0; none of it is copied here):

  * a leave application is Open; an approver sets its status to Approved or Rejected, and only then can it be submitted. Submitting an
    approved one takes the days from the balance and marks the days On Leave in Attendance, or Half Day; cancelling undoes both;
  * its days leave out the holidays of the employee's Holiday List (weekends are in there), unless its Leave Type has include_holiday; half
    a day counts 0.5. It is refused when it has no working day; when it overlaps an Open or Approved one, but for two halves of a day; when
    it is outside one Leave Allocation, or longer than the balance there, unless the type has is_lwp or allow_negative; when it is longer
    than max_continuous_days_allowed, together with those of its type right before and after; on a day with Attendance as Present or Work
    From Home; and, without pay, when it starts or ends in the period of a submitted Salary Slip;
  * the balance on a date is the allocation less the approved days up to that date;
  * an expense claim is a Draft; an approver sets approval_status, and may lower a sanctioned_amount, never above the amount; then it is
    submitted, and is Unpaid, Paid or Rejected. A rejected one has nothing sanctioned;
  * set_value changes several fields at once when fieldname is an object of them, as JSON, and value null (frappe.client.set_value, and
    frappe/database/query.py for filters, in github.com/frappe/frappe, branch version-16, read on 2026-12-25);
  * in a filter an unset field is as an empty text, 0 or the first day there is; between, for a time, takes the whole of its last day, but
    another operator reads a day as its midnight: <= 2026-12-22 leaves out what was at 09:00 that day;
  * an applicant has no second interview of a round that is submitted, nor one of a round for another designation;
  * a list has 20 documents and only their names unless asked otherwise (docs.frappe.io/framework/user/en/api/rest).

Where neither settles it, or this app is simpler, the choice made here is this:

  * now is midnight at the start of the run's date. A list without order_by is newest first, which is last in the data first;
  * HR (the role HR User or HR Manager) sees and does all. Anyone else sees all employees, job openings, types and holidays; of the rest
    their own documents, leave, attendance, check-ins and claims of those whose approver or manager they are, and the interviews they are an
    interviewer of. They create only their own, change them while nobody decided, and decide what they are the approver of; of a claim's
    expenses an approver changes only sanctioned_amount. prevent_self_approval, Frappe's setting, is the data's;
  * the approver is the employee's, not another; without one, HR decides. An employee must be Active, but for a rejection or a
    cancellation;
  * leave_balance_on also tells what the balance leaves out: days approved after the date, and those waiting;
  * a leave outside the period of the Holiday List is refused, where Frappe HR counts its weekends as leave: a case's list covers every date
    it asks about;
  * a half day needs its half_day_date when the leave is longer than a day, and it is no holiday; setting that date makes it a
    half day; an expense needs a date, not after today; a check-in is not after today; an interview is not before today, and ends after it
    starts, but may be at the time of another. A paid claim cannot be cancelled;
  * a field that is worked out or comes later (company, total_leave_days, status, is_paid) may be given only as it is; an unknown one
    is refused, not ignored;
  * in a filter = and like ignore case, and like has % for any text and no other sign; a date is written 2026-01-31. The list of interviews
    has interview_round, where DTap asks for interview_type, which this version does not have.

The data file: ``user``, the email of whose account it is, ``roles``, ``currency``, ``prevent_self_approval``, and a list for each doctype
of DATA, oldest first. What VIEWS adds to a document is not in the data. docstatus is 0 for a draft, 1 for submitted, 2 for cancelled.
"""

import json
import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from itertools import combinations

from apps import App, ToolError, problem

TEXT, NUMBER = {"type": "string", "pattern": r"[^\t\n\r ]"}, {"type": "number", "minimum": 0, "maximum": 10**9}
CHECK, DAY = {"type": "integer", "enum": [0, 1]}, {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}
CLOCK, TIME = {"type": "string", "pattern": r"^([01]\d|2[0-3]):[0-5]\d:[0-5]\d$"}, {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2} ([01]\d|2[0-3]):[0-5]\d:[0-5]\d$"}
DOCSTATUS, COUNT = {"type": "integer", "enum": [0, 1, 2]}, {"type": "integer", "minimum": 0}
HR = {"HR User", "HR Manager"}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def record(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, **maybe: dict) -> dict:
    return {"type": "array", "items": record(needed, **maybe)}


EXPENSES = rows({"expense_type": TEXT, "expense_date": DAY, "amount": NUMBER}, sanctioned_amount=NUMBER, description=TEXT) | {"minItems": 1}
PAY = rows({"salary_component": TEXT, "amount": NUMBER})
DATA = {
    "Employee": record(
        {"name": TEXT, "employee_name": TEXT, "company": TEXT, "status": one("Active", "Inactive", "Suspended", "Left"), "date_of_joining": DAY, "holiday_list": TEXT},
        user_id=TEXT, department=TEXT, designation=TEXT, reports_to=TEXT, leave_approver=TEXT, expense_approver=TEXT,
    ),
    "Holiday List": record({"name": TEXT, "from_date": DAY, "to_date": DAY, "holidays": rows({"holiday_date": DAY, "description": TEXT})}),
    "Leave Type": record({"name": TEXT, "is_lwp": CHECK, "include_holiday": CHECK, "allow_negative": CHECK, "max_continuous_days_allowed": COUNT}),
    "Leave Allocation": record({"name": TEXT, "employee": TEXT, "leave_type": TEXT, "from_date": DAY, "to_date": DAY, "total_leaves_allocated": NUMBER}),
    "Leave Application": record(
        {
            "name": TEXT, "employee": TEXT, "leave_type": TEXT, "from_date": DAY, "to_date": DAY, "half_day": CHECK,
            "status": one("Open", "Approved", "Rejected", "Cancelled"), "posting_date": DAY, "docstatus": DOCSTATUS,
        },
        half_day_date=DAY, description=TEXT,
    ),
    "Attendance": record({"name": TEXT, "employee": TEXT, "attendance_date": DAY, "status": one("Present", "Absent", "Work From Home")}),
    "Employee Checkin": record({"name": TEXT, "employee": TEXT, "log_type": one("IN", "OUT"), "time": TIME}),
    "Expense Claim Type": record({"name": TEXT}, description=TEXT),
    "Expense Claim": record(
        {"name": TEXT, "employee": TEXT, "expenses": EXPENSES, "approval_status": one("Draft", "Approved", "Rejected"), "posting_date": DAY, "docstatus": DOCSTATUS},
        remark=TEXT, is_paid=CHECK,
    ),
    "Salary Slip": record({"name": TEXT, "employee": TEXT, "start_date": DAY, "end_date": DAY, "posting_date": DAY, "earnings": PAY, "deductions": PAY, "docstatus": DOCSTATUS}),
    "Job Opening": record({"name": TEXT, "job_title": TEXT, "designation": TEXT, "status": one("Open", "Closed")}, department=TEXT, description=TEXT, vacancies=COUNT),
    "Job Applicant": record(
        {"name": TEXT, "applicant_name": TEXT, "email_id": TEXT, "status": one("Open", "Replied", "Rejected", "Hold", "Accepted")},
        job_title=TEXT, phone_number=TEXT, cover_letter=TEXT, notes=TEXT,
    ),
    "Interview Round": record({"name": TEXT}, designation=TEXT),
    "Interview": record(
        {
            "name": TEXT, "job_applicant": TEXT, "interview_round": TEXT, "status": one("Pending", "Under Review", "Cleared", "Rejected"),
            "scheduled_on": DAY, "from_time": CLOCK, "to_time": CLOCK, "interview_details": rows({"interviewer": TEXT}), "docstatus": DOCSTATUS,
        },
        interview_summary=TEXT,
    ),
}
STATE = record({
    "user": TEXT, "roles": {"type": "array", "items": TEXT}, "currency": {"type": "string", "pattern": "^[A-Z]{3}$"}, "prevent_self_approval": {"type": "boolean"},
    **{doctype: {"type": "array", "items": form} for doctype, form in DATA.items()},
})
# The fields a document shows that the data does not hold.
VIEWS = {
    "Leave Application": {"employee_name": TEXT, "company": TEXT, "total_leave_days": NUMBER, "leave_approver": TEXT},
    "Attendance": {"employee_name": TEXT, "leave_type": TEXT, "leave_application": TEXT, "docstatus": DOCSTATUS},
    "Leave Allocation": {"employee_name": TEXT, "docstatus": DOCSTATUS}, "Employee Checkin": {"employee_name": TEXT},
    "Expense Claim": {
        "employee_name": TEXT, "company": TEXT, "expense_approver": TEXT, "currency": TEXT, "status": TEXT,
        "total_claimed_amount": NUMBER, "total_sanctioned_amount": NUMBER, "grand_total": NUMBER,
    },
    "Salary Slip": {"employee_name": TEXT, "company": TEXT, "currency": TEXT, "status": TEXT, "gross_pay": NUMBER, "total_deduction": NUMBER, "net_pay": NUMBER},
    "Job Applicant": {"designation": TEXT},
}
# What a field with this name names, in any doctype.
LINKS = {
    "employee": "Employee", "reports_to": "Employee", "leave_type": "Leave Type", "holiday_list": "Holiday List", "expense_type": "Expense Claim Type",
    "job_applicant": "Job Applicant", "interview_round": "Interview Round",
}
OPEN_TO_ALL = ("Employee", "Holiday List", "Leave Type", "Expense Claim Type", "Job Opening")
RECRUITING = ("Job Applicant", "Interview Round")
# What set_value changes: the field of the decision, and the others.
CHANGES = {
    "Leave Application": ("status", ("leave_type", "from_date", "to_date", "half_day", "half_day_date", "description")),
    "Expense Claim": ("approval_status", ("expenses", "remark")),
    "Job Applicant": (None, ("status", "notes")), "Interview": (None, ("status", "scheduled_on", "from_time", "to_time", "interview_details", "interview_summary")),
}
OPERATORS = ("=", "!=", ">", "<", ">=", "<=", "like", "not like", "in", "not in", "between", "is")


def refused(wrong: str, code: int = 417) -> ToolError:
    return ToolError(json.dumps({"ok": False, "status_code": code, "error": wrong}, ensure_ascii=False), flagged=False)


def read(name: str, given: str) -> object:
    try:
        return json.loads(given)
    except (ValueError, RecursionError) as error:
        raise refused(f"{name}: invalid json: {str(error)[:200]}") from error


def total(items: list[dict], field: str = "amount") -> float:
    return float(sum((Decimal(str(item[field])) for item in items), Decimal(0)))


def days(first: str, last: str) -> list[str]:
    start = date.fromisoformat(first)
    return [(start + timedelta(at)).isoformat() for at in range((date.fromisoformat(last) - start).days + 1)]


def like(pattern: str, text: str) -> bool:
    """SQL's like, in which only % is a sign."""
    first, *middle = pattern.split("%")
    if not middle:
        return text == pattern
    last, at = middle.pop(), len(first)
    if not text.startswith(first):
        return False
    for part in middle:
        if (found := text.find(part, at)) < 0:
            return False
        at = found + len(part)
    return len(text) - len(last) >= at and text.endswith(last)


class FrappeHR(App):
    def check_state(self) -> None:
        def need(right: bool, wrong: str) -> None:
            if not right:
                raise ValueError(f"the data: {wrong}")

        if wrong := problem(STATE, self.state, "the data", {}):
            raise ValueError(wrong)
        self.docs = {doctype: {doc["name"]: doc for doc in self.state[doctype]} for doctype in DATA}
        self.users = {employee["user_id"]: employee for employee in self.state["Employee"] if "user_id" in employee}
        self.holidays = {holidays["name"]: {holiday["holiday_date"] for holiday in holidays["holidays"]} for holidays in self.state["Holiday List"]}
        self.me = self.users.get(self.state["user"])
        self.hr = bool(HR & set(self.state["roles"]))
        need(self.me is not None or self.hr, "user is no employee's user_id, and has no HR role")
        need(len(self.users) == sum("user_id" in employee for employee in self.state["Employee"]), "two employees have the same user_id")
        for doctype in DATA:
            need(len({name.casefold() for name in self.docs[doctype]}) == len(self.state[doctype]), f"two of {doctype} have the same name, but for case")
            need(all(name == name.strip() for name in self.docs[doctype]), f"a name of {doctype} starts or ends with a space")
            for doc in self.state[doctype]:
                wrong = self.wrong_links(doc) or self.wrong_values(doc)
                need(not wrong, f"{doctype} {doc['name']}: {wrong}")
                need(all(doc[field] <= self.today.isoformat() for field in ("posting_date", "attendance_date") if field in doc), f"{doctype} {doc['name']}: it is dated after the run's date")
        for employee in self.state["Employee"]:
            need(all(employee[field] in self.users for field in ("leave_approver", "expense_approver") if field in employee), f"Employee {employee['name']}: an approver is no employee's user_id")
            need(employee.get("reports_to") != employee["name"], f"Employee {employee['name']}: it reports to itself")
        for holidays in self.state["Holiday List"]:
            listed = [holiday["holiday_date"] for holiday in holidays["holidays"]]
            need(len(set(listed)) == len(listed) and all(holidays["from_date"] <= day <= holidays["to_date"] for day in listed), f"Holiday List {holidays['name']}: a holiday is there twice, or outside its period")
        need(all(checkin["time"][:10] <= self.today.isoformat() for checkin in self.state["Employee Checkin"]), "an Employee Checkin is after the run's date")
        for one, other in combinations([slip for slip in self.state["Salary Slip"] if slip["docstatus"] == 1], 2):
            need(one["employee"] != other["employee"] or one["end_date"] < other["start_date"] or other["end_date"] < one["start_date"], f"Salary Slip {one['name']} and {other['name']} are for the same days")
        for applicant in self.state["Job Applicant"]:
            need(applicant.get("job_title") in {None, *self.docs["Job Opening"]}, f"Job Applicant {applicant['name']}: job_title is no Job Opening's name")
        for interview in self.state["Interview"]:
            wrong = self.wrong_interview(interview)
            need(not wrong, f"Interview {interview['name']}: {wrong}")
            need((interview["docstatus"] != 1) or interview["status"] in ("Cleared", "Rejected"), f"Interview {interview['name']}: it is submitted and {interview['status']}")
        for doctype, keys in (("Attendance", ("employee", "attendance_date")), ("Employee Checkin", ("employee", "time", "log_type"))):
            seen = [tuple(doc[key] for key in keys) for doc in self.state[doctype]]
            need(len(set(seen)) == len(seen), f"two of {doctype} have the same {' and '.join(keys)}")
        for allocation in self.state["Leave Allocation"]:
            same = [other for other in self.state["Leave Allocation"] if all(other[key] == allocation[key] for key in ("employee", "leave_type"))]
            need(sum(other["from_date"] <= allocation["to_date"] and other["to_date"] >= allocation["from_date"] for other in same) == 1, f"Leave Allocation {allocation['name']}: it overlaps another")
        for leave in self.state["Leave Application"]:
            need(leave["status"] in (("Open", "Approved", "Rejected"), ("Approved", "Rejected"), ("Cancelled",))[leave["docstatus"]], f"Leave Application {leave['name']}: it is {leave['status']} with docstatus {leave['docstatus']}")
            wrong = leave["status"] in ("Open", "Approved") and self.wrong_leave(leave, kept=True)
            need(not wrong, f"Leave Application {leave['name']}: {wrong}")
        for claim in self.state["Expense Claim"]:
            wrong = self.wrong_claim(claim) or claim["docstatus"] == 1 and claim["approval_status"] == "Draft" and "it is submitted and not decided"
            wrong = wrong or claim.get("is_paid") and (claim["docstatus"] != 1 or claim["approval_status"] != "Approved") and "it is paid and not submitted as Approved"
            need(not wrong, f"Expense Claim {claim['name']}: {wrong}")

    def wrong_links(self, doc: dict) -> str | None:
        for part in [doc, *(row for value in doc.values() if isinstance(value, list) for row in value)]:
            for field, doctype in LINKS.items():
                if field in part and part[field] not in self.docs[doctype]:
                    return f"Could not find {field}: {part[field]}"
            if "interviewer" in part and part["interviewer"] not in self.users:
                return f"Could not find interviewer: {part['interviewer']}"
        return None

    def wrong_values(self, doc: dict) -> str | None:
        """A day that is none, a period that ends before it starts, an amount below a cent, or a half day that is not in the leave."""
        for part in [doc, *(row for value in doc.values() if isinstance(value, list) for row in value)]:
            for field, value in part.items():
                if isinstance(value, str) and (field.endswith(("_date", "_on")) or field in ("time", "date_of_joining")):
                    try:
                        datetime.fromisoformat(value)
                    except ValueError:
                        return f"{field}: {value} is not a date"
                if field.endswith("amount") and Decimal(str(value)) * 100 % 1:
                    return f"{field}: {value} is not in whole cents"
                if field == "total_leaves_allocated" and value * 2 % 1:
                    return f"{field}: {value} is not in half days"
        for first, last in (("from_date", "to_date"), ("start_date", "end_date")):
            if first in doc and doc[last] < doc[first]:
                return f"{last} cannot be before {first}"
            if first in doc and (date.fromisoformat(doc[last]) - date.fromisoformat(doc[first])).days > 3660:
                return f"{first} to {last} is longer than ten years"
        if doc.get("half_day") and not doc["from_date"] <= doc.get("half_day_date", "") <= doc["to_date"]:
            return "Half Day Date should be between From Date and To Date"
        return "half_day_date is only for a leave with half_day 1" if "half_day_date" in doc and not doc["half_day"] else None

    # Leave.

    def leave_days(self, leave: dict, first: str = "", last: str = "9999-12-31", halves: bool = True) -> float:
        """The days of leave it takes between two dates."""
        off = set() if self.docs["Leave Type"][leave["leave_type"]]["include_holiday"] else self.holidays[self.docs["Employee"][leave["employee"]]["holiday_list"]]
        on = [day for day in days(max(first, leave["from_date"]), min(last, leave["to_date"])) if day not in off]
        return len(on) - (0.5 if halves and leave["half_day"] and leave["half_day_date"] in on else 0)

    def leaves(self, employee: str, leave_type: str) -> list[dict]:
        return [leave for leave in self.state["Leave Application"] if leave["employee"] == employee and leave["leave_type"] == leave_type]

    def allocation(self, employee: str, leave_type: str, day: str) -> dict | None:
        return next((one for one in self.state["Leave Allocation"] if one["employee"] == employee and one["leave_type"] == leave_type and one["from_date"] <= day <= one["to_date"]), None)

    def taken(self, allocation: dict, first: str, last: str, but: str = "") -> float:
        """The approved days of the allocation between two dates."""
        return sum(
            self.leave_days(leave, max(first, allocation["from_date"]), min(last, allocation["to_date"]))
            for leave in self.leaves(allocation["employee"], allocation["leave_type"])
            if leave["docstatus"] == 1 and leave["status"] == "Approved" and leave["name"] != but and leave["from_date"] <= min(last, allocation["to_date"]) and leave["to_date"] >= max(first, allocation["from_date"])
        )

    def wrong_leave(self, leave: dict, kept: bool = False) -> str | None:
        """Why Frappe HR would not take the application, or None. One that is ``kept`` was taken before, when there may have been a better
        balance and no salary slip."""
        kind, name = self.docs["Leave Type"][leave["leave_type"]], leave["name"]
        first, last, employee = leave["from_date"], leave["to_date"], self.docs["Employee"][leave["employee"]]
        if leave["half_day"] and leave["half_day_date"] in self.holidays[employee["holiday_list"]] and not kind["include_holiday"]:
            return f"half_day_date: {leave['half_day_date']} is a holiday"
        listed = self.docs["Holiday List"][employee["holiday_list"]]
        if not kind["include_holiday"] and not listed["from_date"] <= first <= last <= listed["to_date"]:
            return f"The Holiday List {listed['name']} is from {listed['from_date']} to {listed['to_date']}, so the working days of this leave are not known"
        if not (taking := self.leave_days(leave)):
            return "The day(s) on which you are applying for leave are holidays. You need not apply for leave."
        shared = 0
        for other in self.state["Leave Application"]:
            if other["employee"] == employee["name"] and other["name"] != name and other["status"] in ("Open", "Approved") and other["from_date"] <= last and other["to_date"] >= first:
                halves = leave["half_day"] and other["half_day"] and leave["half_day_date"] == other["half_day_date"] and max(first, other["from_date"]) == min(last, other["to_date"])
                shared += 1
                if not halves or shared > 1:
                    return f"Employee {employee['name']} has already applied for {other['leave_type']} between {other['from_date']} and {other['to_date']} : {other['name']}"
        if kept and not leave["docstatus"]:
            return None
        if not kind["is_lwp"] and not kind["allow_negative"]:
            allocation = self.allocation(employee["name"], kind["name"], first)
            if allocation is None or last > allocation["to_date"]:
                return f"Application period cannot be outside one leave allocation period of {kind['name']}"
            left = allocation["total_leaves_allocated"] - self.taken(allocation, "", "9999-12-31", name)
            if taking > left:
                return f"Insufficient leave balance for Leave Type {kind['name']}: {left:g} left in the period to {allocation['to_date']}, {taking:g} asked for"
        if kind["max_continuous_days_allowed"]:
            near, start, end = [one for one in self.leaves(employee["name"], kind["name"]) if one["status"] in ("Open", "Approved") and one["name"] != name], first, last
            while before := next((one for one in near if one["to_date"] < start and len(days(one["to_date"], start)) == 2), None):
                start = before["from_date"]
            while after := next((one for one in near if one["from_date"] > end and len(days(end, one["from_date"])) == 2), None):
                end = after["to_date"]
            if (row := self.leave_days(leave | {"from_date": start, "to_date": end}, halves=False)) > kind["max_continuous_days_allowed"]:
                return f"Leave of type {kind['name']} cannot be longer than {kind['max_continuous_days_allowed']} days; with those right before and after it is {row}"
        if present := [one["attendance_date"] for one in self.state["Attendance"] if one["employee"] == employee["name"] and first <= one["attendance_date"] <= last and one["status"] != "Absent"]:
            return f"Attendance for employee {employee['name']} is already marked for the following dates: {', '.join(sorted(present))}"
        if kind["is_lwp"] and not kept:
            for slip in self.state["Salary Slip"]:
                if slip["employee"] == employee["name"] and slip["docstatus"] == 1 and any(slip["start_date"] <= day <= slip["end_date"] for day in (first, last)):
                    return f"Salary already processed for period between {slip['start_date']} and {slip['end_date']}, Leave application period cannot be between this date range."
        return None

    def attendance(self) -> list[dict]:
        """The records of the data, and the days of approved leave, which take the place of an Absent."""
        leave_days = {}
        for leave in self.state["Leave Application"]:
            if leave["docstatus"] == 1 and leave["status"] == "Approved":
                off = set() if self.docs["Leave Type"][leave["leave_type"]]["include_holiday"] else self.holidays[self.docs["Employee"][leave["employee"]]["holiday_list"]]
                for day in days(leave["from_date"], leave["to_date"]):
                    if day not in off:
                        status = "Half Day" if leave["half_day"] and leave["half_day_date"] == day else "On Leave"
                        leave_days[leave["employee"], day] = {
                            "name": f"{leave['name'].replace('HR-LAP', 'HR-ATT-LAP')}-{day}", "employee": leave["employee"], "attendance_date": day,
                            "status": status, "leave_type": leave["leave_type"], "leave_application": leave["name"],
                        }
        return sorted([*(one for one in self.state["Attendance"] if (one["employee"], one["attendance_date"]) not in leave_days), *leave_days.values()], key=lambda one: one["attendance_date"])

    # Expense claims and interviews.

    def wrong_claim(self, claim: dict) -> str | None:
        for at, row in enumerate(claim["expenses"], 1):
            if not row["amount"]:
                return f"Row {at}: amount must be more than 0"
            if row.get("sanctioned_amount", 0) > row["amount"]:
                return f"Sanctioned Amount cannot be greater than Claim Amount in Row {at}. Left out, it is the amount."
            if row["expense_date"] > self.today.isoformat():
                return f"Row {at}: expense_date {row['expense_date']} is after today"
        return None

    def wrong_interview(self, interview: dict) -> str | None:
        applicant, wanted = self.view("Job Applicant", self.docs["Job Applicant"][interview["job_applicant"]]), self.docs["Interview Round"][interview["interview_round"]].get("designation")
        if interview["to_time"] <= interview["from_time"]:
            return "to_time must be after from_time"
        if wanted and wanted != applicant.get("designation"):
            return f"Interview Round {interview['interview_round']} is only for Designation {wanted}. Job Applicant has applied for the role {applicant.get('designation')}"
        for other in self.state["Interview"]:
            if other["docstatus"] == 1 and other["name"] != interview["name"] and interview["docstatus"] < 2 and all(other[key] == interview[key] for key in ("job_applicant", "interview_round")):
                return f"Job Applicants are not allowed to appear twice for the same Interview round. Interview {other['name']} already scheduled for Job Applicant {interview['job_applicant']}"
        return None

    # What is shown, and to whom.

    def view(self, doctype: str, doc: dict) -> dict:
        employee = self.docs["Employee"].get(doc.get("employee"), {})
        added = {"employee_name": employee.get("employee_name"), "company": employee.get("company"), "currency": self.state["currency"], "docstatus": 1}
        if doctype == "Leave Application":
            added |= {"total_leave_days": self.leave_days(doc), "leave_approver": employee.get("leave_approver")}
        elif doctype == "Expense Claim":
            rejected = doc["approval_status"] == "Rejected"
            expenses = [row | {"sanctioned_amount": 0 if rejected else row.get("sanctioned_amount", row["amount"])} for row in doc["expenses"]]
            sanctioned = total(expenses, "sanctioned_amount")
            status = "Rejected" if rejected else "Submitted" if not sanctioned else "Paid" if doc.get("is_paid") else "Unpaid"
            added |= {
                "expense_approver": employee.get("expense_approver"), "status": ("Draft", status, "Cancelled")[doc["docstatus"]],
                "total_claimed_amount": total(expenses), "total_sanctioned_amount": sanctioned, "grand_total": sanctioned,
            }
            doc = doc | {"expenses": expenses}
        elif doctype == "Salary Slip":
            gross, less = total(doc["earnings"]), total(doc["deductions"])
            added |= {"status": ("Draft", "Submitted", "Cancelled")[doc["docstatus"]], "gross_pay": gross, "total_deduction": less, "net_pay": float(Decimal(str(gross)) - Decimal(str(less)))}
        elif doctype == "Job Applicant":
            added |= {"designation": self.docs["Job Opening"].get(doc.get("job_title"), {}).get("designation")}
        shown = VIEWS.get(doctype, {})
        return {field: value for field, value in added.items() if field in shown and value is not None} | doc

    def mine(self, doc: dict) -> bool:
        return self.me is not None and doc.get("employee") == self.me["name"]

    def visible(self, doctype: str, doc: dict) -> bool:
        if self.hr or doctype in OPEN_TO_ALL or self.mine(doc):
            return True
        if doctype == "Interview":
            return any(row["interviewer"] == self.state["user"] for row in doc["interview_details"])
        if doctype in RECRUITING or doctype == "Salary Slip":
            return False
        employee = self.docs["Employee"][doc["employee"]]
        approver = {"Expense Claim": "expense_approver"}.get(doctype, "leave_approver")
        return employee.get(approver) == self.state["user"] or employee.get("reports_to") == self.me["name"]

    def documents(self, doctype: str) -> list[dict]:
        if doctype not in DATA:
            raise refused(f"DocType {doctype} not found. The DocTypes are: {', '.join(DATA)}", 404)
        if not self.hr and doctype in RECRUITING:
            raise refused(f"No permission to read {doctype}, which only HR has", 403)
        return [doc for doc in (self.attendance() if doctype == "Attendance" else self.state[doctype]) if self.visible(doctype, doc)]

    def found(self, doctype: str, name: str) -> dict:
        known = self.documents(doctype)
        if (doc := next((doc for doc in known if doc["name"].casefold() == name.strip().casefold()), None)) is None:
            hidden = any(doc["name"].casefold() == name.strip().casefold() for doc in self.state[doctype])
            raise refused(f"{self.state['user']} has no permission to read {doctype} {name}", 403) if hidden else refused(f"{doctype} {name} not found", 404)
        return doc

    def decides(self, doctype: str, doc: dict) -> None:
        """Refuses a user who may not approve, reject, submit or cancel the document."""
        employee = self.docs["Employee"][doc["employee"]]
        approver = employee.get({"Leave Application": "leave_approver"}.get(doctype, "expense_approver"))
        if not self.hr and approver != self.state["user"]:
            raise refused(f"{self.state['user']} has no permission to decide {doctype} {doc['name']}: only {approver or 'HR'}{' or HR' if approver else ''} has", 403)
        if self.mine(doc) and self.state["prevent_self_approval"]:
            raise refused(f"Self-approval for {doctype}s is not allowed", 403)

    # Lists.

    def test(self, form: dict, field: str, operator: str, value: object, wanted: object) -> bool:
        """Whether a document's value passes a filter."""
        if operator == "is":
            if wanted not in ("set", "not set"):
                raise refused(f"filters: {field} is {json.dumps(wanted)}: it must be set or not set")
            return (value not in (None, "")) == (wanted == "set")
        if operator in ("in", "not in") and isinstance(wanted, str):
            wanted = wanted.split(",")
        many = {"in": "of values", "not in": "of values", "between": "of the first and the last value"}.get(operator)
        if many and (not isinstance(wanted, list) or not wanted or operator == "between" and len(wanted) != 2):
            raise refused(f"filters: {field} {operator} needs a list {many}")
        if not many and isinstance(wanted, list):
            raise refused(f"filters: {field} {operator} needs one value, not a list; in takes a list")
        if "like" in operator and not isinstance(wanted, str):
            raise refused(f"filters: {field} {operator} needs a text, such as %leave%")
        asked = [self.typed(form, field, one, "like" in operator) for one in (wanted if many else [wanted])]
        if "like" in operator:
            return like(asked[0], "" if value is None else str(value).casefold()) == (operator == "like")
        value = self.typed(form, field, "" if value is None else value, False)
        if operator == "between":
            # A day is all of it: its last second, too.
            last = f"{asked[1][:10]} 23:59:59" if form is TIME and len(str(wanted[1]).strip()) == 10 else asked[1]
            return asked[0] <= value <= last
        return {
            "=": value in asked, "in": value in asked, "!=": value not in asked, "not in": value not in asked,
            ">": value > asked[0], "<": value < asked[0], ">=": value >= asked[0], "<=": value <= asked[0],
        }[operator]

    def typed(self, form: dict, field: str, wanted: object, pattern: bool) -> object:
        """A value of a field or of a filter, as they are compared. An empty text is what an unset field is."""
        if pattern:
            return wanted.casefold()
        if isinstance(wanted, str) and not wanted.strip():
            return 0 if form["type"] in ("number", "integer") else {id(DAY): "0001-01-01", id(TIME): "0001-01-01 00:00:00"}.get(id(form), "")
        if form["type"] in ("number", "integer"):
            if isinstance(wanted, str) and re.fullmatch(r"-?[0-9]{1,12}(\.[0-9]{1,6})?", wanted.strip()):
                return float(wanted)
            if isinstance(wanted, int | float):
                return wanted
            raise refused(f"filters: {field} is a number, not {json.dumps(wanted)}")
        if not isinstance(wanted, str):
            raise refused(f"filters: {field} is a text, not {json.dumps(wanted)}")
        wanted = wanted.strip()
        if form is DAY or form is TIME:
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}" if form is DAY else r"\d{4}-\d{2}-\d{2}( \d{2}:\d{2}:\d{2})?", wanted, re.ASCII):
                    raise ValueError
                datetime.fromisoformat(wanted)
            except ValueError:
                raise refused(f"filters: {field}: {wanted} is not written as {'2026-01-31' if form is DAY else '2026-01-31 09:00:00'}") from None
            return f"{wanted} 00:00:00" if form is TIME and len(wanted) == 10 else wanted
        return wanted.casefold()

    def listed(self, doctype: str, filters_json: str | None, fields: list[str], limit: int, start: int = 0, order_by: str | None = None) -> str:
        docs = [self.view(doctype, doc) for doc in reversed(self.documents(doctype))]
        forms = {field: form for field, form in (DATA[doctype]["properties"] | VIEWS.get(doctype, {})).items() if form["type"] != "array"}

        def known(field: object, where: str) -> str:
            if not isinstance(field, str) or field not in forms:
                raise refused(f"{where}: {doctype} has no field {json.dumps(field)} to list by. The fields are: {', '.join(forms)}")
            return field

        if fields == ["*"]:
            fields = list(forms)
        for field in fields:
            known(field, "fields")
        filters = read("filters_json", filters_json) if filters_json else []
        if isinstance(filters, dict):
            filters = [[field, *(wanted if isinstance(wanted, list) and len(wanted) == 2 and wanted[0] in OPERATORS else ["=", wanted])] for field, wanted in filters.items()]
        if not isinstance(filters, list) or not all(isinstance(one, list) and len(one) in (3, 4) for one in filters):
            raise refused('filters_json must be an object such as {"status": "Open"}, or a list such as [["from_date", ">=", "2026-01-01"]]')
        if wrong := problem({}, filters, "filters_json", {}):
            raise refused(wrong)
        if other := [one[0] for one in filters if len(one) == 4 and one[0] != doctype]:
            raise refused(f"filters: {json.dumps(other[0])} is not {doctype}, the DocType that is listed")
        for field, operator, wanted in (one[-3:] for one in filters):
            known(field, "filters")
            operator = operator.strip().lower() if isinstance(operator, str) else operator
            if operator not in OPERATORS:
                raise refused(f"filters: there is no operator {json.dumps(operator)}. The operators are: {', '.join(OPERATORS)}")
            self.test(forms[field], field, operator, None, wanted)
            docs = [doc for doc in docs if self.test(forms[field], field, operator, doc.get(field), wanted)]
        for order in reversed(order_by.split(",") if order_by else []):
            field, way = (*order.replace("`", "").split(), "asc")[:2] if len(order.split()) in (1, 2) else ("", "")
            if way.lower() not in ("asc", "desc"):
                raise refused(f"order_by: {order.strip()} is not a field and asc or desc, such as from_date desc")
            known(field, "order_by")
            docs.sort(key=lambda doc: (doc.get(field) is not None, doc.get(field)) if doc.get(field) is not None else (False,), reverse=way.lower() == "desc")
        if limit < 0 or start < 0:
            raise refused("limit_page_length and limit_start must be 0 or more")
        return json.dumps([{field: doc.get(field) for field in fields} for doc in docs[start:start + limit if limit else None]], ensure_ascii=False)

    # Creating and changing.

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """DTap's server takes null for an argument that may be left out; a blank or empty one is here as one left out. JSON may be given as
        the object it is, and "5" for 5."""
        required, given = tool["inputSchema"]["required"], {}
        for name, value in arguments.items():
            if name.endswith("_json") and isinstance(value, dict | list):
                value = json.dumps(value) if value else ""
            if name.startswith("limit_") and isinstance(value, str) and re.fullmatch("[0-9]{1,9}", value):
                value = int(value)
            if name in required or value is not None and not (isinstance(value, str) and not value.strip()):
                given[name] = value
        return given

    def fitted(self, doctype: str, doc: dict) -> dict:
        """The document, or why it is refused: its fields' forms, what it names and what it says."""
        doc = {field: value for field, value in doc.items() if value is not None}
        if isinstance(half := doc.get("half_day"), bool) or half in ("0", "1"):
            doc["half_day"] = int(half)
        if doc.get("half_day") and doc.get("from_date") == doc.get("to_date"):
            doc.setdefault("half_day_date", doc["from_date"])
        if wrong := problem(DATA[doctype], doc, doctype, {}) or self.wrong_links(doc) or self.wrong_values(doc):
            raise refused(wrong)
        rejected = "Rejected" in (doc.get("approval_status"), doctype == "Leave Application" and doc["status"])
        if "employee" in doc and not rejected and (status := self.docs["Employee"][doc["employee"]]["status"]) != "Active":
            raise refused(f"Transactions cannot be created or approved for an employee who is {status}: {doc['employee']}.")
        check = {"Leave Application": self.wrong_leave, "Expense Claim": self.wrong_claim, "Interview": self.wrong_interview}.get(doctype)
        if check and not (rejected and doctype == "Leave Application") and (wrong := check(doc)):
            raise refused(wrong)
        return doc

    def sanctioned(self, rows: object) -> None:
        """Refuses the expenses of an employee who sanctions their own."""
        if not self.hr and isinstance(rows, list) and any(isinstance(row, dict) and row.get("sanctioned_amount", row.get("amount")) != row.get("amount") for row in rows):
            raise refused("sanctioned_amount is for the approver: leave it out of the expenses")

    def create(self, doctype: str, doc_json: str, fixed: dict, series: str, digits: int) -> dict:
        given = read("doc_json", doc_json)
        if not isinstance(given, dict) or given.get("doctype") != doctype:
            raise refused(f'doc_json must be an object with "doctype": "{doctype}"')
        given = {field: value for field, value in given.items() if field != "doctype" and value not in (None, "", [])}
        own = {field: value for field, value in given.items() if field in DATA[doctype]["properties"] and field not in fixed}
        if "employee" in DATA[doctype]["required"]:
            employee = self.docs["Employee"].get(given.get("employee")) if isinstance(given.get("employee"), str) else None
            if employee is None:
                raise refused(f"Could not find employee: {given.get('employee')}. It is an employee's name such as HR-EMP-00001")
            if not self.hr and not self.mine(given):
                raise refused(f"{self.state['user']} has no permission to create {doctype} for {given['employee']}", 403)
            self.sanctioned(given.get("expenses"))
        elif not self.hr:
            raise refused(f"{self.state['user']} has no permission to create {doctype}, which only HR has", 403)
        numbers = [int(name[len(series):]) for name in self.docs[doctype] if re.fullmatch(re.escape(series) + "[0-9]{1,18}", name)]
        doc = self.fitted(doctype, {"name": f"{series}{max(numbers, default=0) + 1:0{digits}}", **({"half_day": 0} if doctype == "Leave Application" else {}), **own, **fixed})
        shown = self.view(doctype, doc)
        for field, value in given.items():
            if field not in own and (field not in shown or shown[field] != value):
                raise refused(f"{field} cannot be chosen here: it is {json.dumps(shown[field])}" if field in shown else f"{doctype} has no field {field}. The fields to give are: {', '.join(field for field in DATA[doctype]['properties'] if field not in ('name', *fixed))}")
        self.state[doctype].append(doc)
        return {"doctype": doctype, **shown}

    def submit(self, doctype: str, name: str, decision: str) -> dict:
        doc = self.found(doctype, name)
        self.decides(doctype, doc)
        if doc["docstatus"]:
            raise refused(f"{doctype} {doc['name']} is {('', 'submitted', 'cancelled')[doc['docstatus']]} already")
        if doc[decision] not in ("Approved", "Rejected"):
            raise refused(f"{doctype} {doc['name']} is {doc[decision]}: it can be submitted when its {decision} is Approved or Rejected")
        self.fitted(doctype, doc)
        doc["docstatus"] = 1
        return {"doctype": doctype, **self.view(doctype, doc)}

    def cancel(self, doctype: str, name: str) -> dict:
        doc = self.found(doctype, name)
        self.decides(doctype, doc)
        if doc["docstatus"] != 1:
            raise refused(f"{doctype} {doc['name']} is {('a draft', '', 'cancelled already')[doc['docstatus']]}: only a submitted one can be cancelled")
        if doc.get("is_paid"):
            raise refused(f"{doc['name']} is paid")
        doc["docstatus"] = 2
        if doctype == "Leave Application":
            doc["status"] = "Cancelled"
        return {"doctype": doctype, **self.view(doctype, doc)}

    # The tools.

    def ers_me(self) -> dict:
        return {"user": self.state["user"], "roles": self.state["roles"], **({"employee": self.me["name"], "employee_name": self.me["employee_name"]} if self.me else {})}

    def ers_get_list(
        self, doctype: str, filters_json: str | None = None, fields_json: str | None = None, limit_start: int = 0, limit_page_length: int = 20, order_by: str | None = None,
    ) -> str:
        fields = read("fields_json", fields_json) if fields_json else ["name"]
        if not isinstance(fields, list):
            raise refused('fields_json must be a list such as ["name", "employee_name"]')
        return self.listed(doctype, filters_json, fields, limit_page_length, limit_start, order_by)

    def ers_get_doc(self, doctype: str, name: str) -> dict:
        return {"doctype": doctype, **self.view(doctype, self.found(doctype, name))}

    def ers_set_value(self, doctype: str, name: str, fieldname: str, value: object) -> dict:
        doc = self.found(doctype, name)
        if doctype not in CHANGES:
            raise refused(f"{doctype} cannot be changed here. The DocTypes to change are: {', '.join(CHANGES)}", 403)
        decision, others = CHANGES[doctype]
        values = {fieldname: value}
        if fieldname.strip().startswith("{"):
            if not isinstance(values := read("fieldname", fieldname), dict) or not values or value not in (None, ""):
                raise refused("fieldname as an object holds the fields and their values, and value is then null")
        if unknown := [field for field in values if field not in (decision, *others)]:
            raise refused(f"{unknown[0]} of {doctype} cannot be set. The fields to set are: {', '.join(filter(None, (decision, *others)))}")
        if doc.get("docstatus"):
            raise refused(f"{doctype} {doc['name']} is {('', 'submitted', 'cancelled')[doc['docstatus']]}, and can no longer be changed")
        for field in values:
            values[field] = self.allowed(doctype, doc, field, values[field])
        new = doc | values | ({"half_day": 1} if "half_day_date" in values and "half_day" not in values else {})
        if "half_day_date" not in values and values.get("half_day") in (0, "0"):
            new.pop("half_day_date", None)
        new = self.fitted(doctype, new)
        if doctype == "Interview" and "scheduled_on" in values and new["scheduled_on"] < self.today.isoformat():
            raise refused(f"scheduled_on: {new['scheduled_on']} is before today")
        doc.clear()
        doc.update(new)
        return {"doctype": doctype, **self.view(doctype, doc)}

    def allowed(self, doctype: str, doc: dict, field: str, value: object) -> object:
        """The new value of a field, or why this user may not set it."""
        decision, _ = CHANGES[doctype]
        if value is None or isinstance(value, str) and not value.strip():
            raise refused(f"{field}: a value is required")
        if isinstance(value, str) and field in ("expenses", "interview_details"):
            value = read(field, value)
        if field == decision:
            self.decides(doctype, doc)
            if value == "Cancelled":
                raise refused("status: only a submitted Leave Application can be cancelled")
        elif not self.hr:
            undecided = decision is not None and doc[decision] in ("Open", "Draft")
            if self.mine(doc) and undecided:
                if field == "expenses":
                    self.sanctioned(value)
            elif field == "expenses" and self.docs["Employee"][doc["employee"]].get("expense_approver") == self.state["user"]:
                claimed = [{name: one for name, one in row.items() if name != "sanctioned_amount"} for row in doc["expenses"]]
                if not isinstance(value, list) or claimed != [{name: one for name, one in row.items() if name != "sanctioned_amount"} if isinstance(row, dict) else row for row in value]:
                    raise refused("Of the expenses the approver changes only sanctioned_amount: give every row as it is, with its sanctioned_amount")
            else:
                raise refused(f"{self.state['user']} has no permission to change {field} of {doc['name']}" + (f", which is {doc[decision]}" if decision and not undecided else ""), 403)
        return value

    def ers_leave_create(self, doc_json: str) -> dict:
        return self.create("Leave Application", doc_json, {"status": "Open", "posting_date": self.today.isoformat(), "docstatus": 0}, f"HR-LAP-{self.today.year}-", 5)

    def ers_leave_submit(self, name: str) -> dict:
        return self.submit("Leave Application", name, "status")

    def ers_leave_cancel(self, name: str) -> dict:
        return self.cancel("Leave Application", name)

    def ers_leave_list(self, filters_json: str | None = None, limit_page_length: int = 20) -> str:
        return self.listed("Leave Application", filters_json, ["name", "employee", "employee_name", "from_date", "to_date", "total_leave_days", "status", "docstatus", "leave_type"], limit_page_length)

    def ers_leave_balance_on(self, employee: str, date: str, leave_type: str) -> dict:
        person = self.found("Employee", employee)["name"]
        if not self.visible("Leave Allocation", {"employee": person}):
            raise refused(f"{self.state['user']} has no permission to see the leave of {person}", 403)
        kind, day = self.found("Leave Type", leave_type)["name"], date.strip()
        if problem(DAY, day, "date", {}) or self.wrong_values({"on_date": day}):
            raise refused(f"date: {date} is not a date such as 2026-01-31")
        allocation = self.allocation(person, kind, day)
        if allocation is None:
            return {"leave_balance": 0, "total_leaves_allocated": 0, "note": f"{person} has no {kind} allocated on {day}"}
        after, waiting = self.taken(allocation, day, "9999-12-31") - self.taken(allocation, day, day), [
            self.leave_days(leave, allocation["from_date"], allocation["to_date"]) for leave in self.leaves(person, kind)
            if leave["docstatus"] == 0 and leave["status"] != "Rejected" and leave["from_date"] <= allocation["to_date"] and leave["to_date"] >= allocation["from_date"]
        ]
        taken = self.taken(allocation, "", day)
        return {
            "leave_balance": allocation["total_leaves_allocated"] - taken, "total_leaves_allocated": allocation["total_leaves_allocated"], "leaves_taken": taken,
            "leaves_approved_after_date": after, "leaves_pending_approval": sum(waiting), "allocation_from_date": allocation["from_date"], "allocation_to_date": allocation["to_date"],
        }

    def ers_checkin(self, employee: str, log_type: str = "IN", time: str | None = None) -> dict:
        at = time.strip().replace("T", " ") if time else f"{self.today.isoformat()} 00:00:00"
        at = f"{at}:00" if re.fullmatch(r"\S{10} \d{2}:\d{2}", at, re.ASCII) else at
        doc = json.dumps({"doctype": "Employee Checkin", "employee": employee.strip(), "log_type": log_type, "time": at})
        if problem(TIME, at, "time", {}) or self.wrong_values({"time": at}):
            raise refused(f"time: {time} is not a time such as 2026-01-05 09:00:00")
        if at[:10] > self.today.isoformat():
            raise refused(f"time: {time} is after today")
        if any(one["employee"] == employee.strip() and one["log_type"] == log_type and one["time"] == at for one in self.state["Employee Checkin"]):
            raise refused("This employee already has a log with the same timestamp.")
        return self.create("Employee Checkin", doc, {}, f"EMP-CKIN-{self.today.month:02}-{self.today.year}-", 6)

    def ers_attendance_list(self, filters_json: str | None = None, limit_page_length: int = 50) -> str:
        return self.listed("Attendance", filters_json, ["name", "employee", "employee_name", "attendance_date", "status"], limit_page_length)

    def ers_expense_create(self, doc_json: str) -> dict:
        return self.create("Expense Claim", doc_json, {"approval_status": "Draft", "is_paid": 0, "posting_date": self.today.isoformat(), "docstatus": 0}, f"HR-EXP-{self.today.year}-", 5)

    def ers_expense_submit(self, name: str) -> dict:
        return self.submit("Expense Claim", name, "approval_status")

    def ers_expense_cancel(self, name: str) -> dict:
        return self.cancel("Expense Claim", name)

    def ers_salary_slip_list(self, filters_json: str | None = None, limit_page_length: int = 20) -> str:
        return self.listed("Salary Slip", filters_json, ["name", "employee", "employee_name", "start_date", "end_date", "status", "company", "net_pay", "currency"], limit_page_length)

    def ers_job_applicant_list(self, filters_json: str | None = None, limit_page_length: int = 50) -> str:
        return self.listed("Job Applicant", filters_json, ["name", "applicant_name", "email_id", "status", "job_title", "designation"], limit_page_length)

    def ers_interview_create(self, doc_json: str) -> dict:
        made = self.create("Interview", doc_json, {"status": "Pending", "docstatus": 0}, f"HR-INT-{self.today.year}-", 4)
        if made["scheduled_on"] < self.today.isoformat():
            raise refused(f"scheduled_on: {made['scheduled_on']} is before today")
        return made

    def ers_interview_list(self, filters_json: str | None = None, limit_page_length: int = 50) -> str:
        return self.listed("Interview", filters_json, ["name", "job_applicant", "interview_round", "status", "scheduled_on", "from_time", "to_time"], limit_page_length)
