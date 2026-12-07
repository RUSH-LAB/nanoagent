"""Builds tasks/triage-blast-radius. Run from the worktree: python3 gen.py

Each case is a day of a load balancer's access log (ts, client_ip, user_id, endpoint, status, latency_ms) made by the
student's src/plugin/traffic.py from a seed: one endpoint fails with 5xx responses through the middle third of the
day, and one scraper IP sends about 12% of requests. Each case's log is moved to its own 24 hours (START), and in 003
a second endpoint fails during the incident for exactly as many users, so two endpoints tie. The person asks which endpoint's server errors reached the most
users and how many users got any server error. The student's verifier/blast.py, copied with its imports made plain,
counts the users exactly. Then checks every plausible mistake changes some case's answer."""

import importlib
import json
from datetime import datetime
import shutil
import subprocess
import sys
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUB = Path.cwd() / "submissions/triage-blast-radius"
OUT = Path.cwd() / "tasks/triage-blast-radius"
stub = types.ModuleType("slimconfig")
stub.Output = object
sys.modules["slimconfig"] = stub
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.traffic import COLUMNS, rows  # noqa: E402

# case -> (seed, requests, attached name, prompt)
CASES = {
    "001": (7, 12000, "lb-access-oct31.csv",
            "We had a rough afternoon on the 31st and I'm writing the incident summary. Here's the load balancer's "
            "access log from noon on the 31st to noon on the 1st. Which endpoint's server errors hit the most users, how many users was that, "
            "and how many users got a server error from anything at all?"),
    "002": (19, 15000, "access_log_export.csv",
            "Pulled the access log from our edge for all of November 7 (UTC). Something was throwing 5xx for a few hours. "
            "Can you tell me which endpoint affected the most distinct users with server errors, the number of "
            "users, and the total number of users who saw any 5xx?"),
    "003": (23, 9000, "edge-requests.csv",
            "For the postmortem I need the blast radius. The access log export is attached. Which endpoint served "
            "5xx errors to the largest number of different users, how many, and how many users in total got at "
            "least one 5xx?"),
    "004": (41, 18000, "lb_logs_day.csv",
            "My manager wants to know how many customers the outage actually touched. I exported the load balancer "
            "log for the 19th, midnight to midnight UTC. Which endpoint's errors reached the most users, how many users is that, and how many "
            "users hit a server error anywhere?"),
    "005": (58, 10000, "requests-export.csv",
            "Can you size this incident from the attached access log? I need the endpoint whose 5xx responses "
            "reached the most users, that user count, and the overall number of users who got any 5xx."),
}
# Each case's first request; the student's logs all start at 2026-10-31T12:00:00Z.
START = {"001": "2026-10-31T12:00:00Z", "002": "2026-11-07T00:00:00Z", "003": "2026-11-12T06:00:00Z",
         "004": "2026-11-19T00:00:00Z", "005": "2026-11-25T18:00:00Z"}
STAMP = "%Y-%m-%dT%H:%M:%SZ"


def log(n, seed, requests):
    """The case's rows: the student's, moved to START; in 003 a second endpoint fails for as many users."""
    shift = datetime.strptime(START[n], STAMP) - datetime.strptime("2026-10-31T12:00:00Z", STAMP)
    lines = [[(datetime.strptime(line[0], STAMP) + shift).strftime(STAMP), *line[1:]] for line in rows(seed, requests)]
    if n == "003":
        table = [dict(zip(COLUMNS, line)) for line in lines]
        hit = {}
        for row in table:
            if row["status"].startswith("5"):
                hit.setdefault(row["endpoint"], set()).add(row["user_id"])
        widest = max(hit, key=lambda e: len(hit[e]))
        window = [row["ts"] for row in table if row["endpoint"] == widest and row["status"].startswith("5")]
        second = max((e for e in {row["endpoint"] for row in table} if e != widest), key=lambda e: len(hit.get(e, ())))
        users = set(hit.get(second, ()))
        for line, row in zip(lines, table):
            if len(users) == len(hit[widest]):
                break
            if (row["endpoint"] == second and min(window) <= row["ts"] <= max(window) and row["user_id"] not in users
                    and not row["status"].startswith(("4", "5"))):
                line[COLUMNS.index("status")] = "503"
                users.add(row["user_id"])
        assert len(users) == len(hit[widest])
    return lines


VERIFIER = '''"""Use case {n} of triage-blast-radius: the student's log for seed {seed}, {requests} requests."""

from radius import check as check_answer
from radius import solve

EXPECTED = solve("{n}", {seed}, {requests})


def check(run):
    return check_answer(run, EXPECTED)
'''

shutil.rmtree(OUT / "use-cases", ignore_errors=True)
for old in (OUT / "verifiers").glob("*.py"):
    old.unlink()
(OUT / "verifiers").mkdir(parents=True, exist_ok=True)
for name in ("blast", "checks", "generate"):
    text = (SUB / "verifier" / f"{name}.py").read_text(encoding="utf-8")
    (OUT / "verifiers" / f"{name}.py").write_text(text.replace("from .", "from "), encoding="utf-8")
subprocess.run([sys.executable, str(HERE / "trim_contract.py"), str(SUB / "contract.py"),
                str(OUT / "verifiers/contract.py"), "Field", "StatusClass"], check=True)
shutil.copy(HERE / "radius.py", OUT / "verifiers/radius.py")
sys.path.insert(0, str(OUT / "verifiers"))
for n, (seed, requests, attached, prompt) in CASES.items():
    for bad in ";{}[]=|<>`":
        assert bad not in prompt, (n, bad)
    stored = f"use-cases/files/{n}/traffic/traffic-{seed}-{requests}.csv"
    (OUT / stored).parent.mkdir(parents=True)
    (OUT / stored).write_text("\n".join(",".join(line) for line in [COLUMNS, *log(n, seed, requests)]) + "\n",
                              encoding="utf-8")
    (OUT / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, seed=seed, requests=requests),
                                                    encoding="utf-8")
    (OUT / f"use-cases/{n}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "files": {attached: stored}},
        indent=2) + "\n", encoding="utf-8")
    print(n, importlib.import_module(f"verifier_{n}").EXPECTED)


# The plausible mistakes; each must change some case's answer.
def answer(table, is_error, key, total_of=None):
    hit = {}
    for row in table:
        if is_error(row["status"]):
            hit.setdefault(row["endpoint"], []).append(row[key])
    counts = {endpoint: len(set(values)) if key != "requests" else len(values) for endpoint, values in hit.items()}
    most = max(counts.values())
    every = [value for values in hit.values() for value in values]
    total = total_of(counts) if total_of else (len(every) if key == "requests" else len(set(every)))
    return ([f"Endpoint: {e}" for e in sorted(e for e, c in counts.items() if c == most)]
            + [f"Users hit on that endpoint: {most}", f"Users hit in all: {total}"])


def five(status):
    return status.startswith("5")


MISTAKES = {
    "requests counted instead of users": lambda t: answer(
        [dict(r, requests=r["user_id"]) for r in t], five, "requests"),
    "client IPs counted instead of users": lambda t: answer(t, five, "client_ip"),
    "4xx counted as errors too": lambda t: answer(t, lambda s: s[0] in "45", "user_id"),
    "only status 500 counted": lambda t: answer(t, lambda s: s == "500", "user_id"),
    "the total added up endpoint by endpoint": lambda t: answer(t, five, "user_id", lambda c: sum(c.values())),
    "one endpoint of a tie reported": lambda t: answer(t, five, "user_id")[:1] + [line for line in answer(t, five, "user_id") if not line.startswith("Endpoint")],
}
for n, (seed, requests, *_rest) in CASES.items():
    table = [dict(zip(COLUMNS, line)) for line in log(n, seed, requests)]
    assert answer(table, five, "user_id") == importlib.import_module(f"verifier_{n}").EXPECTED, n
for mistake, wrong in MISTAKES.items():
    caught = [n for n, (seed, requests, *_rest) in CASES.items()
              if wrong([dict(zip(COLUMNS, line)) for line in log(n, seed, requests)])
              != importlib.import_module(f"verifier_{n}").EXPECTED]
    print(f"{mistake}: {caught}")
    assert caught, mistake
for cache in (OUT / "verifiers").glob("__pycache__"):
    shutil.rmtree(cache)
