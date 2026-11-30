"""A scripted agent with no LLM, written from the handbook (src/plugin/data/handbook.md) alone: it imports
nothing of the plugin's rules. It follows the step plan through a ``call(tool, arguments)`` function and
returns the submission it would make, so the tests can run each scenario end to end."""

MONTHS = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
LISTED = {
    "only_service_offered",
    "coach_costlier_or_longer",
    "overnight_no_normal_rest",
    "disability_or_medical_need",
    "chancellor_written_authorization",
}


def ordinal(date):
    """Days from 0001-01-01 to the date YYYY-MM-DD (proleptic Gregorian): only differences matter."""
    year, month, day = (int(part) for part in date.split("-"))
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    prior = year - 1
    return 365 * prior + prior // 4 - prior // 100 + prior // 400 + sum(MONTHS[: month - 1]) + (leap and month > 2) + day


def needs_receipt(line):  # rule 3
    if line["category"] in ("airfare", "lodging", "registration"):
        return True
    if line["category"] == "host_gift":
        return line["amount_cents"] >= 2500
    return line["amount_cents"] >= 7500


def audit(report):
    minutes, per_diem = report["total_trip_minutes"], report["federal_combined_per_diem_cents"]
    long_term, short = minutes >= 43200, minutes < 1440  # C4, C5
    pay, reason, seen = {}, {}, set()
    lines = sorted(report["lines"], key=lambda line: line["line_id"])
    for line in lines:  # C1 checks 1-3
        lid, key = line["line_id"], (line["receipt_id"], line["category"], line["date"], line["amount_cents"])
        if line["receipt_id"] is not None and key in seen:
            reason[lid] = "duplicate_line"  # C2
        elif line["incurred_for"] != "business":
            reason[lid] = "personal_expense"  # C9
        elif needs_receipt(line) and line["receipt_id"] is None:
            reason[lid] = "missing_receipt"
        if line["receipt_id"] is not None:
            seen.add(key)
        if lid in reason:
            pay[lid] = 0
    rooms = {}  # first-night ordinal -> (nights, reimbursed nightly room)
    for line in lines:  # check 4, everything but M&IE
        lid, amount = line["line_id"], line["amount_cents"]
        if lid in pay or line["category"] in ("meal", "incidental"):
            continue
        pay[lid] = amount
        if line["category"] == "lodging":
            stay = line["lodging"]
            cap = per_diem if long_term else 33300  # C6, C7
            excused = not long_term and (stay["conference_hotel"] or stay["price_comparison_attached"])
            nightly = stay["nightly_rate_cents"] if excused else min(stay["nightly_rate_cents"], cap)
            if nightly < stay["nightly_rate_cents"]:
                pay[lid] = nightly * stay["nights"] + stay["taxes_and_fees_cents"]
                reason[lid] = "subsistence_over_per_diem" if long_term else "lodging_over_cap"
            rooms[ordinal(line["date"])] = (stay["nights"], nightly)
        elif line["category"] == "airfare" and line["airfare"]["cabin"] != "coach":
            if line["airfare"]["cabin_justification"] not in LISTED:  # C8
                pay[lid], reason[lid] = line["airfare"]["coach_fare_cents"], "non_coach_unjustified"
        elif line["category"] == "host_gift" and amount > 7500:  # C10
            pay[lid], reason[lid] = 7500, "host_gift_over_cap"
    used = {}
    for line in lines:  # M&IE: C3, C4, C7
        lid, amount = line["line_id"], line["amount_cents"]
        if lid in pay:
            continue
        if short and not rooms:
            pay[lid], reason[lid] = 0, "mie_short_trip_no_overnight"
            continue
        if short:
            bucket, cap, code = "whole trip", 9200, "mie_over_cap"
        elif long_term:
            day = ordinal(line["date"])
            room = sum(nightly for first, (nights, nightly) in rooms.items() if first <= day < first + nights)
            bucket, cap, code = line["date"], max(0, per_diem - room), "subsistence_over_per_diem"
        else:
            bucket, cap, code = line["date"], 9200, "mie_over_cap"
        paid = min(amount, max(0, cap - used.get(bucket, 0)))
        used[bucket] = used.get(bucket, 0) + paid
        pay[lid] = paid
        if paid < amount:
            reason[lid] = code
    return {
        "flags": [{"line_id": lid, "reason": reason[lid]} for lid in sorted(reason)],
        "total_reimbursable_cents": sum(pay.values()),
    }


def run(scenario, call):
    """(the tool calls made, in order, as (tool, arguments); the submission)."""
    calls = [("get_expense_report", {"scenario": scenario})]
    report = call(*calls[-1])
    return calls, audit(report)
