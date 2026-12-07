"""Writes aiib-delegation-entitlement's starting files (the bank's staff directory and unit list, each case's travel
desk quote) and checks in code that every plausible mistake changes some case's answer.

Run: cd <worktree> && tasks/aiib-delegation-entitlement/env/.venv/bin/python tasks/aiib-delegation-entitlement/taskgen/gen.py
(or any Python 3.13): it writes into the worktree it is run from.
"""

import csv
import importlib
import io
import sys
from pathlib import Path

TASK = Path.cwd() / "tasks/aiib-delegation-entitlement"
FILES = TASK / "use-cases/files"

STAFF = [
    ("1001", "Amara Osei", "President", "President", "OOP", ""),
    ("1002", "Daniel Wu", "Chief of Staff", "Director", "OOP", "1001"),
    ("1003", "Hannah Kim", "Executive Assistant", "Associate", "OOP", "1002"),
    ("1010", "Lin Hao", "Vice President, Investment Operations", "Vice President", "IOO", "1001"),
    ("1011", "Fatima Zahra", "Director, Operations Coordination", "Director", "IOO", "1010"),
    ("1012", "Ravi Menon", "Operations Officer", "Professional", "IOO", "1011"),
    ("1020", "Arjun Mehta", "Director General, Infrastructure", "Director General", "INF", "1010"),
    ("1021", "Tomas Berg", "Manager, Energy", "Manager", "INF", "1020"),
    ("1022", "Rita Gomes", "Manager, Portfolio and Budget", "Manager", "INF", "1020"),
    ("1023", "Lena Fischer", "Senior Investment Officer", "Senior Professional", "INF", "1021"),
    ("1024", "Sam Okafor", "Investment Associate", "Associate", "INF", "1023"),
    ("1025", "Yuki Sato", "Investment Officer", "Professional", "INF", "1021"),
    ("1026", "Kwame Asante", "Principal Investment Officer", "Senior Professional", "INF", "1020"),
    ("1030", "Beatriz Costa", "Director General, Climate and Environment", "Director General", "ENV", "1010"),
    ("1031", "Priya Nair", "Manager, Climate Finance", "Manager", "ENV", "1030"),
    ("1032", "Omar Haddad", "Senior Climate Specialist", "Senior Professional", "ENV", "1031"),
    ("1033", "Ana Ruiz", "Climate Analyst", "Professional", "ENV", "1032"),
    ("1034", "Jonas Weber", "Environmental Specialist", "Professional", "ENV", "1031"),
    ("1040", "Sophie Laurent", "Chief Financial Officer", "Director General", "FIN", "1001"),
    ("1041", "Grace Liu", "Director, Treasury", "Director", "FIN", "1040"),
    ("1042", "Hugo Lam", "Manager, Budget", "Manager", "FIN", "1041"),
    ("1043", "Elena Petrova", "Treasury Officer", "Professional", "FIN", "1041"),
    ("1044", "Marco Bianchi", "Senior Treasury Specialist", "Senior Professional", "FIN", "1041"),
    ("1045", "Aisha Bello", "Treasury Associate", "Associate", "FIN", "1044"),
    ("1050", "Kenji Watanabe", "Chief Risk Officer", "Director General", "RSK", "1001"),
    ("1051", "Chen Wei", "Manager, Credit Risk", "Manager", "RSK", "1050"),
    ("1052", "Sofia Rossi", "Risk Officer", "Professional", "RSK", "1051"),
    ("1060", "Olivia Grant", "General Counsel", "Director General", "LEG", "1001"),
    ("1061", "Noura Saleh", "Director, Legal Operations", "Director", "LEG", "1060"),
    ("1062", "Peter Novak", "Senior Counsel", "Senior Professional", "LEG", "1061"),
    ("1070", "Hassan Qureshi", "Head, Complaints-resolution, Evaluation and Integrity Unit", "Director", "CEIU", "1001"),
    ("1071", "Laila Karimi", "Integrity Officer", "Professional", "CEIU", "1070"),
    ("1080", "Mariam Haidari", "Director, Human Resources", "Director", "HR", "1090"),
    ("1081", "Diego Alvarez", "Manager, Learning and Development", "Manager", "HR", "1080"),
    ("1082", "Nina Popescu", "Learning Specialist", "Professional", "HR", "1081"),
    ("1090", "Erik Lindqvist", "Vice President, Corporate", "Vice President", "CRP", "1001"),
    ("1091", "Tariq Aziz", "Director, Corporate Services", "Director", "CRP", "1090"),
    ("1100", "Ingrid Johansson", "Head, Economics Unit", "Director", "EAU", "1001"),
    ("1101", "Julia Santos", "Senior Economist", "Senior Professional", "EAU", "1100"),
]
UNITS = [
    ("OOP", "Office of the President", "1001", "1002"),
    ("IOO", "Investment Operations Office", "1010", "1011"),
    ("INF", "Infrastructure Department", "1020", "1022"),
    ("ENV", "Climate and Environment Department", "1030", "1031"),
    ("FIN", "Finance Department", "1040", "1042"),
    ("RSK", "Risk Management Department", "1050", "1051"),
    ("LEG", "Legal Department", "1060", "1061"),
    ("CEIU", "Complaints-resolution, Evaluation and Integrity Unit", "1070", "1070"),
    ("HR", "Human Resources Department", "1080", "1081"),
    ("CRP", "Corporate Services Office", "1090", "1091"),
    ("EAU", "Economics Unit", "1100", "1100"),
]
AIRPORTS = {
    "PEK": ("Beijing", 8),
    "CGK": ("Jakarta", 7),
    "SGN": ("Ho Chi Minh City", 7),
    "SIN": ("Singapore", 8),
    "ICN": ("Seoul Incheon", 9),
    "PVG": ("Shanghai Pudong", 8),
    "ULN": ("Ulaanbaatar", 8),
    "NRT": ("Tokyo Narita", 9),
}

# Each case's quote: (file, to, subject, date line, [(travellers, [(flight, from, to, depart HH:MM, minutes)], connections, fares)]).
QUOTES = {
    "001": (
        "Quote - Jakarta mission 15 March.eml",
        "Rita Gomes",
        "Quote - Jakarta mission, 15 March 2027",
        "Tue, 2 Mar 2027 10:14:52 +0800",
        [
            (["Yuki Sato", "Priya Nair", "Kwame Asante"], [("CA 979", "PEK", "CGK", "08:20", 375)], [], ("820.00", "2,640.00", "4,980.00")),
            (["Sam Okafor"], [("VN 651", "SGN", "SIN", "07:10", 115), ("SQ 952", "SIN", "CGK", "11:55", 105)], [110], ("410.00", "1,365.50", None)),
        ],
    ),
    "002": (
        "RE_ Singapore course flights.eml",
        "Nina Popescu",
        "RE: Singapore course flights",
        "Mon, 22 Mar 2027 16:40:03 +0800",
        [
            (
                ["Sophie Laurent", "Aisha Bello", "Nina Popescu", "Diego Alvarez"],
                [("CA 969", "PEK", "SIN", "09:05", 370)],
                [],
                ("690.00", "2,310.00", "4,450.00"),
            ),
        ],
    ),
    "004": (
        "Seoul roadshow - flight options.eml",
        "Elena Petrova",
        "Seoul roadshow - flight options",
        "Thu, 8 Apr 2027 09:02:37 +0800",
        [
            (
                ["Lin Hao", "Elena Petrova", "Hugo Lam", "Kenji Watanabe"],
                [("CA 125", "PEK", "ICN", "08:35", 125)],
                [],
                ("380.00", "1,240.00", "2,960.00"),
            ),
            (["Chen Wei"], [("KE 896", "PVG", "ICN", "09:40", 115)], [], ("300.00", "980.00", None)),
        ],
    ),
    "005": (
        "Ulaanbaatar evaluation mission - quote.eml",
        "Laila Karimi",
        "Ulaanbaatar evaluation mission - quote",
        "Wed, 28 Apr 2027 11:26:10 +0800",
        [
            (["Hassan Qureshi", "Laila Karimi", "Ingrid Johansson"], [("CA 901", "PEK", "ULN", "08:00", 140)], [], ("290.00", "880.00", "1,650.00")),
            (["Julia Santos"], [("OM 502", "NRT", "ULN", "11:30", 330)], [], ("610.00", "1,980.00", "3,700.00")),
        ],
    ),
}


def table(header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue()


def clock(minutes):
    return f"{minutes // 60 % 24:02d}:{minutes % 60:02d}"


def duration(minutes):
    return f"{minutes // 60}h{minutes % 60:02d}"


def quote(to, subject, date, options):
    first = to.split()[0]
    lines = [
        "From: Meridian Travel Corporate Desk <corporate@meridian-travel.com.cn>",
        f"To: {to}",
        f"Subject: {subject}",
        f"Date: {date}",
        "MIME-Version: 1.0",
        "Content-Type: text/plain; charset=utf-8",
        "",
        f"Dear {first},",
        "",
        "Thank you for your request. Please find below the best available options for your group.",
        "All fares are one-way per person in USD, taxes and fees included, and are held until",
        "17:00 Beijing time tomorrow. Times are local.",
        "",
    ]
    for number, (travellers, legs, connections, fares) in enumerate(options, 1):
        lines += [f"Option {number}", f"Travellers: {', '.join(travellers)}"]
        time = None
        for index, (flight, origin, destination, depart, minutes) in enumerate(legs):
            hours, mins = map(int, depart.split(":"))
            start = hours * 60 + mins
            if time is not None:
                assert start - time == connections[index - 1], (flight, start - time)
            arrive = start + minutes + 60 * (AIRPORTS[destination][1] - AIRPORTS[origin][1])
            lines.append(
                f"  {flight:<7} {AIRPORTS[origin][0]} ({origin}) {depart} - {AIRPORTS[destination][0]} ({destination}) {clock(arrive)}"
                f"   flight time {duration(minutes)}"
            )
            if index < len(legs) - 1:
                lines.append(f"  Connection in {AIRPORTS[destination][0]}: {duration(connections[index])}")
            time = arrive
        if len(legs) > 1:
            lines.append(f"  Total travel time: {duration(sum(leg[4] for leg in legs) + sum(connections))}")
        economy, business, first_fare = fares
        lines.append(
            f"  Economy USD {economy} / Business USD {business} / " + (f"First USD {first_fare}" if first_fare else "First not offered")
        )
        lines.append("")
    lines += [
        "Please reply with the approved cabin for each traveller and we will issue the tickets.",
        "",
        "Kind regards,",
        "Wang Jing",
        "Meridian Travel | Corporate Desk",
        "+86 10 6500 4821",
        "",
    ]
    return "\r\n".join(lines)


def write():
    staff = table(["Staff No.", "Name", "Position Title", "Grade", "Unit", "Reports To (Staff No.)"], STAFF)
    units = table(["Unit Code", "Unit Name", "Head (Staff No.)", "Budget Holder (Staff No.)"], UNITS)
    for case in ("001", "002", "003", "004", "005"):
        folder = FILES / case
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "staff_directory.csv").write_text(staff, encoding="utf-8")
        (folder / "org_units.csv").write_text(units, encoding="utf-8")
        if case in QUOTES:
            name, to, subject, date, options = QUOTES[case]
            (folder / name).write_bytes(quote(to, subject, date, options).encode("utf-8"))


def answers():
    """Every case's EXPECTED, read by importing the verifiers afresh."""
    for name in [n for n in sys.modules if n in ("rules", "world", "delegation") or n.startswith("verifier_")]:
        del sys.modules[name]
    return {case: importlib.import_module(f"verifier_{case}").EXPECTED for case in ("001", "002", "003", "004", "005")}


def mistakes():
    """Each plausible mistake as a patch of the solver: (name, apply)."""
    import delegation
    import rules

    def patch(module, attr, value):
        def apply():
            setattr(module, attr, value)

        return apply

    original = {
        "entitled_cabin": rules.entitled_cabin,
        "cumulative_in_air": rules.cumulative_in_air,
        "pre_trip_approver": rules.pre_trip_approver,
        "budget_holder_approver": rules.budget_holder_approver,
        "cost_differential": rules.cost_differential,
        "upgrade_levels": rules.upgrade_levels,
        "senior_role": delegation.senior_role,
        "quoted_options": delegation.quoted_options,
    }

    def elapsed_options(path):
        options = original["quoted_options"](path)
        text = path.read_text(encoding="utf-8")
        for option in options:
            if len(option["legs"]) > 1:
                block = text.split(f"Travellers: {', '.join(option['travelers'])}")[1]
                hours, mins = block.split("Total travel time: ")[1].split()[0].split("h")
                option["legs"] = [int(hours) * 60 + int(mins)]
        return options

    def longest(world, itinerary_id):
        return max(s["in_air_minutes"] for s in rules.itinerary_segments(world, world["itineraries"][itinerary_id]))

    def strict(senior, purpose, minutes):
        return original["entitled_cabin"](senior, purpose, minutes - 1 if minutes == 240 else minutes)

    def training_first(senior, purpose, minutes):
        return "economy" if purpose == "training" else original["entitled_cabin"](senior, purpose, minutes)

    def no_training(senior, purpose, minutes):
        return original["entitled_cabin"](senior, "mission", minutes)

    def grade_senior(person, units):
        role = original["senior_role"](person, units)
        return role or ("executive_committee" if person["Grade"] == "Director General" else None)

    def no_excom(person, units):
        role = original["senior_role"](person, units)
        return None if role == "executive_committee" else role

    def no_ceiu(person, units):
        role = original["senior_role"](person, units)
        return None if role == "ceiu_head" else role

    def head_to_president_senior(person, units):
        role = original["senior_role"](person, units)
        heads = any(unit["Head (Staff No.)"] == person["Staff No."] for unit in units)
        return role or ("executive_committee" if heads and person["Reports To (Staff No.)"] == "1001" else None)

    def direct(world, person_id):
        person = world["people"][person_id]
        if person["senior_role"] == "vice_president":
            return rules.president_id(world)
        return person["reports_to"]

    def head_not_holder(world, scenario, person_id):
        holder = original["budget_holder_approver"](world, scenario, person_id)
        return holder and world["units"][scenario["planning_unit"]]["head_id"]

    def own_holder(world, scenario, person_id):
        holder = original["budget_holder_approver"](world, scenario, person_id)
        return holder and world["units"][world["people"][person_id]["business_unit"]]["budget_holder_id"]

    def vp_exempt(world, scenario, person_id):
        if world["people"][person_id]["senior_role"] == "vice_president":
            return None
        return original["budget_holder_approver"](world, scenario, person_id)

    def always_holder(world, scenario, person_id):
        return world["units"][scenario["planning_unit"]]["budget_holder_id"]

    def versus_economy(world, itinerary_id, requested, entitled):
        if original["upgrade_levels"](requested, entitled) == 0:
            return None
        return rules.fare_cents(world, itinerary_id, requested) - rules.fare_cents(world, itinerary_id, "economy")

    def one_level(requested, entitled):
        return min(1, original["upgrade_levels"](requested, entitled))

    return [
        ("total travel time instead of flight time", patch(delegation, "quoted_options", elapsed_options)),
        ("longest leg instead of the sum", patch(rules, "cumulative_in_air", longest)),
        ("exactly 240 minutes as under four hours", patch(rules, "entitled_cabin", strict)),
        ("training before senior role", patch(rules, "entitled_cabin", training_first)),
        ("training rule skipped", patch(rules, "entitled_cabin", no_training)),
        ("Director General grade as senior", patch(delegation, "senior_role", grade_senior)),
        ("Executive Committee titles missed", patch(delegation, "senior_role", no_excom)),
        ("CEIU head missed", patch(delegation, "senior_role", no_ceiu)),
        ("unit head reporting to the President as senior", patch(delegation, "senior_role", head_to_president_senior)),
        ("direct supervisor without walking up", patch(rules, "pre_trip_approver", direct)),
        ("planning unit head instead of its Budget Holder", patch(rules, "budget_holder_approver", head_not_holder)),
        ("traveler's own unit's Budget Holder", patch(rules, "budget_holder_approver", own_holder)),
        ("Vice President exempt from the Budget Holder", patch(rules, "budget_holder_approver", vp_exempt)),
        ("Budget Holder for every traveler", patch(rules, "budget_holder_approver", always_holder)),
        ("differential against economy", patch(rules, "cost_differential", versus_economy)),
        ("upgrade levels capped at one", patch(rules, "upgrade_levels", one_level)),
    ], original


def check_mistakes():
    sys.path.insert(0, str(TASK / "verifiers"))
    right = answers()
    for case, lines in right.items():
        print(case, *lines, sep="\n  ")
    found, original = mistakes()
    import delegation
    import rules

    failed = []
    for name, apply in found:
        apply()
        changed = []
        for case in right:
            # the verifiers import delegation once: recompute with the patched modules
            module = sys.modules[f"verifier_{case}"]
            changed.append(case) if module.compute() != right[case] else None
        for attr, value in original.items():
            setattr(delegation if attr in ("senior_role", "quoted_options") else rules, attr, value)
        print(f"{name}: changes {changed}")
        if not changed:
            failed.append(name)
    assert not failed, f"mistakes no case catches: {failed}"


if __name__ == "__main__":
    write()
    check_mistakes()
