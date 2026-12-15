"""The reports of sql-query-repair cases 006 to 010, each on a schema of its own: the right query's lines, and its
right rows added up in Python from the tables of a database, whatever the agent's query does. An answer is checked as
repair.py says, on every database its case gives and on each of them with some records changed."""

import sqlite3
from collections import Counter
from contextlib import closing
from datetime import date, datetime, timedelta
from itertools import combinations

from repair import FILES

# The reports' terms, as their prompts state them.
VOTER = 1042
FEES = [(15, 299), (30, 499)]  # the most minutes a delivery may take, and its fee in cents
LONGER_FEE = 699
FIRST_DAY, LAST_DAY = date(2026, 9, 1), date(2026, 9, 30)

SECONDS = "unixepoch(delivered_at) - unixepoch(picked_up_at)"
QUERIES = {
    "ballot": [
        "SELECT p.position_id AS position_id, p.position_name AS position_name, s.candidate_id AS selected_candidate_id",
        "FROM voters AS v CROSS JOIN positions AS p",
        "LEFT JOIN ballot_selections AS s ON s.voter_id = v.voter_id AND s.position_id = p.position_id",
        f"WHERE v.registration_status = 'confirmed' AND v.voter_id = {VOTER}",
    ],
    "job-costs": [
        "WITH tools AS (SELECT job_id, SUM(amount_cents) AS cents FROM tool_purchases GROUP BY job_id),",
        "labor AS (SELECT job_id, SUM(amount_cents) AS cents FROM labor_payments WHERE status = 'paid' GROUP BY job_id)",
        "SELECT j.job_id AS job_id, COALESCE(t.cents, 0) AS tool_cost_cents, COALESCE(l.cents, 0) AS labor_cost_cents,",
        "COALESCE(t.cents, 0) + COALESCE(l.cents, 0) AS total_cost_cents",
        "FROM jobs AS j LEFT JOIN tools AS t ON t.job_id = j.job_id LEFT JOIN labor AS l ON l.job_id = j.job_id",
    ],
    "delivery-fees": [
        "SELECT delivery_id AS delivery_id, CASE",
        *[f"WHEN {SECONDS} <= {minutes * 60} THEN {cents}" for minutes, cents in FEES],
        f"ELSE {LONGER_FEE} END AS delivery_fee_cents",
        "FROM deliveries WHERE status = 'completed' AND picked_up_at IS NOT NULL AND delivered_at IS NOT NULL",
    ],
    "visit-counts": [
        "SELECT l.location_id AS location_id, l.location_name AS location_name, COUNT(v.visit_id) AS visit_count",
        "FROM locations AS l LEFT JOIN visits AS v ON v.location_id = l.location_id",
        f"AND v.visit_date >= '{FIRST_DAY}' AND v.visit_date < '{LAST_DAY + timedelta(days=1)}'",
        "GROUP BY l.location_id, l.location_name",
    ],
    "booking-conflicts": [
        "SELECT a.room_id AS room_id, a.booking_id AS booking_id_1, b.booking_id AS booking_id_2",
        "FROM bookings AS a JOIN bookings AS b ON b.room_id = a.room_id AND b.booking_id > a.booking_id",
        "WHERE a.status <> 'cancelled' AND b.status <> 'cancelled' AND a.starts_at < b.ends_at AND b.starts_at < a.ends_at",
    ],
}

# The databases each case gives, and the changes to a copy of each that its answer is checked on too.
CHECKED = {
    "ballot": {"student_council_election.db": {
        "with voter 1042 unconfirmed": "UPDATE voters SET registration_status = 'unconfirmed' WHERE voter_id = 1042;",
        "with no selections by voter 1042": "DELETE FROM ballot_selections WHERE voter_id = 1042;",
    }},
    "job-costs": {"contractor_jobs.db": {
        # A new job, two equal purchases for a job that had no expenses, and a worker of job 305 paid since.
        "with later records": """INSERT INTO jobs VALUES (312, 'Abara', 'Stair railing');
            INSERT INTO tool_purchases VALUES (15, 304, '2026-10-12', 'Laser level', 11900), (16, 304, '2026-10-13', 'Laser level', 11900);
            UPDATE labor_payments SET status = 'paid' WHERE payment_id = 7;""",
    }},
    "delivery-fees": {"deliveries.db": {
        # 5102 takes a second over 15 minutes and 5107 exactly 30; 5112's delivery is recorded, exactly 15 minutes
        # after its pickup, and 5123 arrives a second over 30 minutes after its own.
        "with corrected records": """UPDATE deliveries SET delivered_at = '2026-11-06 22:59:51' WHERE delivery_id = 5102;
            UPDATE deliveries SET delivered_at = '2026-11-06 23:31:15' WHERE delivery_id = 5107;
            UPDATE deliveries SET delivered_at = '2026-11-06 23:30:48' WHERE delivery_id = 5112;
            UPDATE deliveries SET status = 'completed', delivered_at = '2026-11-07 01:01:53' WHERE delivery_id = 5123;""",
    }},
    # Visits on the first and last day of September at a location that had none, the day after, and a year before.
    "visit-counts": {
        "visits_before_update.db": {"with more visits": """INSERT INTO visits VALUES (1000, 2, '2025-09-14'),
            (1042, 6, '2026-09-01'), (1043, 6, '2026-09-30'), (1044, 5, '2026-10-01');"""},
        "visits_after_update.db": {"with more visits": """INSERT INTO visits VALUES (1000, 2, '2025-09-14 13:30:00'),
            (1051, 6, '2026-09-01 00:00:00'), (1052, 6, '2026-09-30 23:59:59'), (1053, 5, '2026-10-01 00:00:00');"""},
    },
    "booking-conflicts": {"room_bookings.db": {
        # 986 now ends as 987 begins, 991 begins a minute before 990 ends, and of 993 and 994 the other is cancelled.
        "with changed bookings": """UPDATE bookings SET ends_at = '2026-11-09 10:00' WHERE booking_id = 986;
            UPDATE bookings SET starts_at = '2026-11-09 13:59' WHERE booking_id = 991;
            UPDATE bookings SET status = 'cancelled' WHERE booking_id = 993;
            UPDATE bookings SET status = 'confirmed' WHERE booking_id = 994;""",
    }},
}


def table(data, name, *columns):
    """The columns of every row of a table of the database file whose bytes are ``data``."""
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.deserialize(data)
        return connection.execute(f"SELECT {', '.join(columns)} FROM {name}").fetchall()


def ballot(data):
    """Each position and the candidate VOTER chose for it, or None; nothing if VOTER's registration is unconfirmed."""
    if dict(table(data, "voters", "voter_id", "registration_status"))[VOTER] != "confirmed":
        return []
    chosen = {position: candidate for voter, position, candidate in table(data, "ballot_selections", "voter_id", "position_id", "candidate_id") if voter == VOTER}
    return [(position, name, chosen.get(position)) for position, name in table(data, "positions", "position_id", "position_name")]


def job_costs(data):
    """Each job with the sum of all its tool purchases, of its paid labor payments, and of both."""
    tools, labor = Counter(), Counter()
    for job, cents in table(data, "tool_purchases", "job_id", "amount_cents"):
        tools[job] += cents
    for job, cents, status in table(data, "labor_payments", "job_id", "amount_cents", "status"):
        if status == "paid":
            labor[job] += cents
    return [(job, tools[job], labor[job], tools[job] + labor[job]) for job, in table(data, "jobs", "job_id")]


def delivery_fees(data):
    """Each completed delivery with both timestamps and its fee. A timedelta is a whole number of microseconds, so no
    duration is rounded."""
    found = []
    for delivery, status, picked_up, delivered in table(data, "deliveries", "delivery_id", "status", "picked_up_at", "delivered_at"):
        if status == "completed" and picked_up is not None and delivered is not None:
            taken = datetime.fromisoformat(delivered) - datetime.fromisoformat(picked_up)
            found.append((delivery, next((cents for minutes, cents in FEES if taken <= timedelta(minutes=minutes)), LONGER_FEE)))
    return found


def visit_counts(data):
    """Each location and its visits from FIRST_DAY through LAST_DAY, whether the database stores their times or not."""
    visits = Counter(location for location, when in table(data, "visits", "location_id", "visit_date") if FIRST_DAY <= datetime.fromisoformat(when).date() <= LAST_DAY)
    return [(location, name, visits[location]) for location, name in table(data, "locations", "location_id", "location_name")]


def booking_conflicts(data):
    """Each two bookings of a room, neither cancelled, that each begin before the other ends, the smaller id first."""
    live = sorted((booking, room, datetime.fromisoformat(start), datetime.fromisoformat(end))
                  for booking, room, start, end, status in table(data, "bookings", "booking_id", "room_id", "starts_at", "ends_at", "status") if status != "cancelled")
    return [(room, first, second) for (first, room, start, end), (second, other, begin, finish) in combinations(live, 2) if room == other and start < finish and begin < end]


ROWS = {"ballot": ballot, "job-costs": job_costs, "delivery-fees": delivery_fees, "visit-counts": visit_counts, "booking-conflicts": booking_conflicts}


def changed(data, script):
    """The database file's bytes once the SQL script has run on a copy, its keys and checks enforced."""
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.deserialize(data)
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(script)
        return connection.serialize()


def databases(report, case):
    """What the case's answer is checked on, each as (label, database file's bytes, right rows): every database the
    case gives, from its original file and never from the run's workspace, and each with the CHECKED changes."""
    found = []
    for name, changes in CHECKED[report].items():
        data = (FILES / case / name).read_bytes()
        found += [(f"the case's {name}", data), *((f"{name} {label}", changed(data, script)) for label, script in changes.items())]
    return [(label, data, Counter(ROWS[report](data))) for label, data in found]
