"""Writes triage-heavy-hitters' five cases: the student's seeded access logs (traffic.rows) as the load balancer's
export, the on-call engineer's question in words, verifiers on the student's exact counts, and checks every plausible
mistake changes some case: python3 gen.py <repo>"""

import json
import shutil
import sys
from collections import Counter
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/triage-heavy-hitters"
sys.path[:0] = [str(REPO / "submissions/triage-heavy-hitters/src"), str(REPO / "submissions/triage-heavy-hitters")]
from plugin.traffic import COLUMNS, rows  # noqa: E402

sys.path.insert(0, str(TASK / "verifiers"))
import triage  # noqa: E402

CASES = {
    "001": (14, 6000, "Error rate alarm went off. I've attached the access log export from the load balancer. Which "
                      "endpoint are the 5xx errors coming from, and is it one of our high-traffic endpoints (10% or "
                      "more of all requests)?"),
    "002": (16, 8000, "We got paged for a spike in server errors overnight. Here's the access log for the day. Can you "
                      "find the endpoint behind most of the 5xx responses, how many it served, and whether it's a "
                      "big-traffic endpoint for us, meaning at least a tenth of all requests?"),
    "003": (4, 5000, "5xx alert fired, access log attached. which endpoint is throwing them and how many? also is it "
                     "one of the endpoints that gets 10% or more of our traffic"),
    "004": (9, 10000, "I'm writing up yesterday's incident. From the attached access log, which endpoint served the "
                      "most server errors, how many 5xx did it serve out of how many in total, and did that endpoint "
                      "carry at least 10% of all requests?"),
    "005": (5, 7000, "The error budget dashboard dipped and I need to know where to look. The access log export is "
                     "attached. Which endpoint has the most 5xx, and is it high traffic? We call anything with 10% of "
                     "requests or more high traffic."),
}

VERIFIER = '''"""Use case {n} of triage-heavy-hitters: the student's log for seed {seed}, {requests} requests."""

from triage import check_hotspot, hotspot_lines

EXPECTED = hotspot_lines("{n}")


def check(run):
    return check_hotspot(run, EXPECTED)
'''


def misread(log, *, non_2xx=False, only_500=False, share_of_errors=False, busiest=False):
    def error(status):
        return status[0] != "2" if non_2xx else status == "500" if only_500 else status[0] == "5"
    errors = Counter(r[3] for r in log if error(r[4]))
    traffic = Counter(r[3] for r in log)
    endpoint = traffic.most_common(1)[0][0] if busiest else errors.most_common(1)[0][0]
    share = errors[endpoint] / sum(errors.values()) if share_of_errors else traffic[endpoint] / len(log)
    return [f"Endpoint: {endpoint}", f"Endpoint 5xx: {errors[endpoint]}", f"All 5xx: {sum(errors.values())}",
            f"High traffic: {'yes' if share >= 0.1 else 'no'}"]


MISTAKES = {"4xx counted as errors": {"non_2xx": True}, "only status 500 counted": {"only_500": True},
            "high traffic judged by share of the errors": {"share_of_errors": True},
            "the busiest endpoint blamed": {"busiest": True}}
logs = {}
for folder in (TASK / "use-cases/files").glob("*"):
    shutil.rmtree(folder)
for n, (seed, requests, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / n
    folder.mkdir(parents=True)
    logs[n] = rows(seed, requests)
    (folder / "access_log.csv").write_text("\n".join(",".join(line) for line in [COLUMNS, *logs[n]]) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(n=n, seed=seed, requests=requests), encoding="utf-8")
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py",
           "files": {"access_log.csv": f"use-cases/files/{n}/access_log.csv"}}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")
    expected = triage.hotspot_lines(n)
    assert expected == misread(logs[n]), (n, expected)
    print(n, expected)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [n for n in CASES if misread(logs[n], **kw) != misread(logs[n])]
    print(f"{mistake:44} {' '.join(changed) or 'NONE'}")
    bad |= not changed
shutil.rmtree(TASK / "verifiers/__pycache__", ignore_errors=True)
sys.exit(1 if bad else 0)
