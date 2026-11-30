"""The toy G-28 audit (handbook rules 1-9 and clarifications C1-C12): every line's reimbursable amount and
reason, and the oracle answer (the flagged lines and the corrected total).

Pure standard library and integer cents only, so the sandboxed verifier runs the same code. Vendored
byte-identical into src/plugin/ and verifier/ (a test checks the two copies).
"""

from .world import day_number

MIE_CAP_CENTS = 9200  # rule 5: CONUS M&IE cap per day, trips under 30 days
LODGING_CAP_CENTS = 33300  # rule 4: room rate per night before taxes and mandatory fees
RECEIPT_FROM_CENTS = 7500  # rule 3: meals, incidentals, local transport, miscellaneous of $75 or more
HOST_GIFT_RECEIPT_FROM_CENTS = 2500  # rule 3: a host gift of $25 or more
HOST_GIFT_CAP_CENTS = 7500  # rule 9
DAY_MINUTES = 1440  # C4: "less than 24 hours" is total_trip_minutes < 1440
LONG_TERM_MINUTES = 30 * DAY_MINUTES  # C5: "30 days or more" is total_trip_minutes >= 43200

ALWAYS_RECEIPT = ("airfare", "lodging", "registration")
MIE = ("meal", "incidental")
GATE_REASONS = ("duplicate_line", "personal_expense", "missing_receipt")
LISTED_CIRCUMSTANCES = (
    "only_service_offered",
    "coach_costlier_or_longer",
    "overnight_no_normal_rest",
    "disability_or_medical_need",
    "chancellor_written_authorization",
)


def regime(report):
    """short (< 24 h), standard (24 h up to 30 days) or long_term (30 days or more), from total_trip_minutes."""
    minutes = report["total_trip_minutes"]
    if minutes < DAY_MINUTES:
        return "short"
    return "long_term" if minutes >= LONG_TERM_MINUTES else "standard"


def receipt_needed(line):
    """(whether an original receipt is required for this line, the rule in words)."""
    category, amount = line["category"], line["amount_cents"]
    if category in ALWAYS_RECEIPT:
        return True, f"every {category} line needs a receipt"
    if category == "host_gift":
        needed = amount >= HOST_GIFT_RECEIPT_FROM_CENTS
        return needed, f"a host gift of {HOST_GIFT_RECEIPT_FROM_CENTS} cents or more needs a receipt"
    return amount >= RECEIPT_FROM_CENTS, f"a {category} line of {RECEIPT_FROM_CENTS} cents or more needs a receipt"


def gate(lines):
    """Checks 1-3 (C1): each line's (reason, why) when it is a duplicate, personal or missing a receipt, else None."""
    first_seen, gated = {}, {}
    for line in lines:
        lid = line["line_id"]
        key = (line["receipt_id"], line["category"], line["date"], line["amount_cents"])
        if line["receipt_id"] is not None and key in first_seen:
            why = (
                f"{lid} repeats {first_seen[key]} (same receipt {line['receipt_id']}, {line['category']}, {line['date']}, "
                f"{line['amount_cents']} cents): an expense is paid once (rule 1, C2)"
            )
            gated[lid] = ("duplicate_line", why)
            continue
        if line["receipt_id"] is not None:
            first_seen[key] = lid
        if line["incurred_for"] != "business":
            gated[lid] = ("personal_expense", f"{lid} is incurred_for {line['incurred_for']}: personal expenses are never paid (rule 2)")
            continue
        needed, rule = receipt_needed(line)
        if needed and line["receipt_id"] is None:
            why = f"{lid} {line['category']} of {line['amount_cents']} cents has no receipt: {rule} (rule 3)"
            gated[lid] = ("missing_receipt", why)
    return gated


def lodging_result(line, kind, per_diem):
    """(reimbursable cents, reason or None, why) for a lodging line that passed checks 1-3 (rule 4, C6, C7)."""
    stay, lid = line["lodging"], line["line_id"]
    rate, nights, taxes = stay["nightly_rate_cents"], stay["nights"], stay["taxes_and_fees_cents"]
    if kind == "long_term":
        cap, reason, name = per_diem, "subsistence_over_per_diem", f"the combined per diem {per_diem} (long-term trip, C7)"
    else:
        cap, reason, name = LODGING_CAP_CENTS, "lodging_over_cap", f"the {LODGING_CAP_CENTS} cap (rule 4)"
    if rate <= cap:
        return line["amount_cents"], None, f"{lid} room {rate} per night is within {name}"
    if kind != "long_term" and (stay["conference_hotel"] or stay["price_comparison_attached"]):
        why = "the conference hotel" if stay["conference_hotel"] else "price comparisons are attached"
        return line["amount_cents"], None, f"{lid} room {rate} per night is above {LODGING_CAP_CENTS}, but {why} (rule 4)"
    paid = cap * nights + taxes
    return paid, reason, (
        f"{lid} room {rate} per night > {name}: pays {nights} x {cap} + {taxes} taxes and fees = {paid}"
    )


def airfare_result(line):
    """(reimbursable cents, reason or None, why) for an airfare line that passed checks 1-3 (rule 7, C8)."""
    air, lid = line["airfare"], line["line_id"]
    if air["cabin"] == "coach":
        return line["amount_cents"], None, f"{lid} is a coach fare"
    if air["cabin_justification"] in LISTED_CIRCUMSTANCES:
        return line["amount_cents"], None, f"{lid} {air['cabin']} fare with {air['cabin_justification']}, a listed circumstance (rule 7)"
    return air["coach_fare_cents"], "non_coach_unjustified", (
        f"{lid} {air['cabin']} fare {line['amount_cents']} with {air['cabin_justification']}, not a listed circumstance: "
        f"pays the coach fare {air['coach_fare_cents']} (rule 7, C8)"
    )


def night_room_cents(results, lines, date):
    """Room cents reimbursed for the night that starts on ``date``, over the lodging lines already decided."""
    day = day_number(date)
    total = 0
    for line in lines:
        if line["category"] != "lodging" or line["line_id"] not in results or results[line["line_id"]][1] in GATE_REASONS:
            continue
        first = day_number(line["date"])
        if first <= day < first + line["lodging"]["nights"]:
            paid = results[line["line_id"]][0] - line["lodging"]["taxes_and_fees_cents"]
            total += paid // line["lodging"]["nights"]
    return total


def audit_lines(report):
    """Every line in line_id order: {line_id, amount_cents, reimbursable_cents, reason (or None), why}."""
    lines = sorted(report["lines"], key=lambda line: line["line_id"])
    kind, per_diem, minutes = regime(report), report["federal_combined_per_diem_cents"], report["total_trip_minutes"]
    gated = gate(lines)
    results = {lid: (0, reason, why) for lid, (reason, why) in gated.items()}
    for line in lines:  # non-M&IE category rules (check 4)
        lid = line["line_id"]
        if lid in results or line["category"] in MIE:
            continue
        if line["category"] == "lodging":
            results[lid] = lodging_result(line, kind, per_diem)
        elif line["category"] == "airfare":
            results[lid] = airfare_result(line)
        elif line["category"] == "host_gift" and line["amount_cents"] > HOST_GIFT_CAP_CENTS:
            results[lid] = (HOST_GIFT_CAP_CENTS, "host_gift_over_cap", f"{lid} host gift {line['amount_cents']} > {HOST_GIFT_CAP_CENTS} cap: pays {HOST_GIFT_CAP_CENTS} (rule 9, C10)")
        else:
            results[lid] = (line["amount_cents"], None, f"{lid} {line['category']} is paid in full")
    overnight = any(
        line["category"] == "lodging" and line["line_id"] not in gated for line in lines
    )  # C4: a receipted business lodging line supports an overnight stay
    spent, parts = {}, {}
    for line in lines:  # M&IE lines (rules 5-6, C3-C5, C7)
        lid = line["line_id"]
        if lid in results:
            continue
        amount = line["amount_cents"]
        if kind == "short" and not overnight:
            results[lid] = (0, "mie_short_trip_no_overnight", (
                f"trip {minutes} min is < {DAY_MINUTES} and no receipted business lodging line supports an overnight "
                f"stay, so no M&IE (rule 6, C4)"
            ))
            continue
        if kind == "short":
            bucket, cap, reason = "trip", MIE_CAP_CENTS, "mie_over_cap"
            label = f"trip {minutes} min < {DAY_MINUTES} with an overnight stay: one {MIE_CAP_CENTS} cap for the whole trip (rule 6, C4)"
        elif kind == "standard":
            bucket, cap, reason = line["date"], MIE_CAP_CENTS, "mie_over_cap"
            label = f"{line['date']} M&IE cap {MIE_CAP_CENTS} (rule 5, C3)"
        else:
            room = night_room_cents(results, lines, line["date"])
            bucket, cap, reason = line["date"], max(0, per_diem - room), "subsistence_over_per_diem"
            label = f"trip {minutes} min >= {LONG_TERM_MINUTES}: {line['date']} per diem {per_diem} - room {room} = {cap} for M&IE (C7)"
        used = spent.get(bucket, 0)
        paid = min(amount, max(0, cap - used))
        spent[bucket] = used + paid
        parts.setdefault(bucket, []).append((lid, amount))
        claimed = sum(value for _, value in parts[bucket])
        sums = f"{' + '.join(f'{part} {value}' for part, value in parts[bucket])} = {claimed}"
        if paid < amount:
            results[lid] = (paid, reason, f"{label}: {sums} > {cap}, so {lid} pays {paid}")
        else:
            results[lid] = (paid, None, f"{label}: {sums} <= {cap}")
    return [
        {
            "line_id": line["line_id"],
            "amount_cents": line["amount_cents"],
            "reimbursable_cents": results[line["line_id"]][0],
            "reason": results[line["line_id"]][1],
            "why": results[line["line_id"]][2],
        }
        for line in lines
    ]


def oracle(report):
    """The one correct audit: the flagged lines (by line_id) with their reasons, and the corrected total."""
    audited = audit_lines(report)
    return {
        "flags": [{"line_id": item["line_id"], "reason": item["reason"]} for item in audited if item["reason"] is not None],
        "total_reimbursable_cents": sum(item["reimbursable_cents"] for item in audited),
    }
