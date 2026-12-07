"""Writes web-log-parser's five cases (an nginx error.log each, use cases, verifiers) and prints each answer next to
what its plausible misreadings give. Run from the repo root."""

import json
import sys
from pathlib import Path

TASK = Path("tasks/web-log-parser")
sys.path.insert(0, str(TASK / "verifiers"))
import weblog  # noqa: E402
from weblog import answer  # noqa: E402

REQ = 'client: {c}, server: {h}, request: "{m} {r} HTTP/1.1"'
UP = ', upstream: "http://127.0.0.1:8080{r}", host: "{h}"'
T = {
    "refused": "connect() failed (111: Connection refused) while connecting to upstream, " + REQ + UP,
    "up_timeout": "upstream timed out (110: Connection timed out) while reading response header from upstream, " + REQ + UP,
    "nofile": 'open() "/var/www/{h}{r}" failed (2: No such file or directory), ' + REQ + ', host: "{h}"',
    "perm_file": 'open() "/var/www/{h}{r}" failed (13: Permission denied), ' + REQ + ', host: "{h}"',
    "perm_sock": "connect() to unix:/run/php/php8.2-fpm.sock failed (13: Permission denied) while connecting to "
                 "upstream, " + REQ + ', upstream: "fastcgi://unix:/run/php/php8.2-fpm.sock:", host: "{h}"',
    "premature": "upstream prematurely closed connection while reading response header from upstream, " + REQ + UP,
    "reset": "recv() failed (104: Connection reset by peer) while reading response header from upstream, " + REQ + UP,
    "nolive": "no live upstreams while connecting to upstream, " + REQ + ', upstream: "http://backend{r}", host: "{h}"',
    "buffered": "an upstream response is buffered to a temporary file /var/cache/nginx/proxy_temp/3/07/0000000073 "
                "while reading upstream, " + REQ + UP,
    "bigbody": "client intended to send too large body: 10485761 bytes, " + REQ + ', host: "{h}"',
    "client_timeout": "client timed out (110: Connection timed out) while reading client request headers, "
                      "client: {c}, server: {h}",
    "forbidden": "access forbidden by rule, " + REQ + ', host: "{h}"',
    "fcgi_nofile": 'FastCGI sent in stderr: "PHP message: PHP Warning:  include(/var/www/{h}/config.local.php): '
                   'Failed to open stream: No such file or directory" while reading response header from upstream, '
                   + REQ + ', upstream: "fastcgi://unix:/run/php/php8.2-fpm.sock:", host: "{h}"',
    "ssl": "SSL_do_handshake() failed (SSL: error:0A00006C:SSL routines::bad key share) while SSL handshaking, "
           "client: {c}, server: 0.0.0.0:443",
    "signal": "signal process started",
    "workers": "start worker process {r}",
}
LEVEL = {"buffered": "warn", "signal": "notice", "workers": "notice", "client_timeout": "info", "ssl": "info",
         "fcgi_nofile": "warn"}
NO_CONN = {"signal", "workers"}


def log(host, day, events, pid=2817):
    """events: (HH:MM:SS, template, request path or worker pid, client, method)."""
    lines, conn = [], 140
    for clock, kind, path, client, method in events:
        level = LEVEL.get(kind, "error")
        text = T[kind].format(c=client, h=host, r=path, m=method)
        conn += 7
        conn_part = "" if kind in NO_CONN else f"*{conn} "
        lines.append(f"{day} {clock} [{level}] {pid}#{pid}: {conn_part}{text}")
    return "\n".join(lines) + "\n"


def e(clock, kind, path="/", client="203.0.113.24", method="GET"):
    return (clock, kind, path, client, method)


CASES = {
    "001": dict(
        what="a night's log: refused connections to the upstream count as connection refused, timeouts as timeout",
        host="shop.example.com", day="2026/11/18",
        events=[e("00:12:04", "signal"), e("00:12:04", "workers", "2817"),
                e("01:03:51", "nofile", "/favicon.ico", "198.51.100.7"),
                e("01:44:10", "refused", "/api/cart", "198.51.100.23"),
                e("01:44:11", "refused", "/api/cart", "198.51.100.23", "POST"),
                e("01:44:19", "nolive", "/api/products", "203.0.113.90"),
                e("02:30:02", "up_timeout", "/api/checkout", "192.0.2.14", "POST"),
                e("02:31:45", "up_timeout", "/api/checkout", "192.0.2.14", "POST"),
                e("03:10:33", "premature", "/api/search?q=boots", "198.51.100.61"),
                e("04:22:08", "bigbody", "/api/upload", "203.0.113.5", "POST"),
                e("05:05:59", "refused", "/api/orders", "192.0.2.77"),
                e("06:40:12", "nofile", "/apple-touch-icon.png", "198.51.100.140")],
        prompt="Our shop site had a rough night. The nginx error log from the server is attached. Can you tell me "
               "what kinds of problems it shows and how many of each?"),
    "002": dict(
        what="only entries from the deploy at 14:15 on, the one at exactly 14:15:00 included",
        host="api.northwind.io", day="2026/11/24", window=("2026/11/24 14:15:00", None),
        events=[e("13:02:17", "up_timeout", "/v2/reports", "10.0.4.18"),
                e("13:40:55", "up_timeout", "/v2/reports", "10.0.4.18"),
                e("14:09:30", "refused", "/v2/users", "10.0.4.22"),
                e("14:14:59", "refused", "/v2/users", "10.0.4.22"),
                e("14:15:00", "signal"), e("14:15:00", "workers", "4410"),
                e("14:15:00", "premature", "/v2/users/91", "10.0.4.31"),
                e("14:21:47", "reset", "/v2/orders", "10.0.4.18"),
                e("14:33:02", "premature", "/v2/orders", "10.0.4.18", "POST"),
                e("15:01:18", "up_timeout", "/v2/reports", "10.0.4.40"),
                e("15:47:26", "nofile", "/robots.txt", "10.0.4.9")],
        prompt="We deployed the new API build at 2:15 this afternoon (server time). Can you go through the attached "
               "nginx error log and count what's gone wrong since the deploy, by type?"),
    "003": dict(
        what="a PHP site: permission denied on the PHP socket and a missing include, though both mention upstream",
        host="blog.lindqvist.se", day="2026/12/01",
        events=[e("08:00:41", "perm_sock", "/index.php", "198.51.100.3"),
                e("08:00:44", "perm_sock", "/wp-login.php", "198.51.100.3", "POST"),
                e("08:01:09", "perm_sock", "/index.php", "203.0.113.200"),
                e("08:17:30", "fcgi_nofile", "/index.php", "198.51.100.3"),
                e("08:26:12", "perm_file", "/wp-content/uploads/2026/11/plan.pdf", "192.0.2.41"),
                e("09:12:50", "forbidden", "/.git/config", "203.0.113.66"),
                e("09:12:51", "forbidden", "/.env", "203.0.113.66"),
                e("10:45:03", "ssl", "/", "192.0.2.199")],
        prompt="hi, my blog started throwing 502s this morning after I moved it to a new server. here's the nginx "
               "error log. what kinds of errors are in it and how many of each?"),
    "004": dict(
        what="only 9:00 up to 10:00: the entry at exactly 10:00:00 is outside the hour",
        host="booking.harborview.travel", day="2026/11/30", window=("2026/11/30 09:00:00", "2026/11/30 10:00:00"),
        events=[e("08:58:14", "up_timeout", "/search", "203.0.113.11"),
                e("09:00:02", "refused", "/availability", "203.0.113.12"),
                e("09:04:37", "refused", "/availability", "198.51.100.88"),
                e("09:18:21", "up_timeout", "/search", "203.0.113.11"),
                e("09:31:05", "nofile", "/static/img/hero-winter.webp", "192.0.2.150"),
                e("09:52:40", "nolive", "/book", "198.51.100.88", "POST"),
                e("10:00:00", "refused", "/availability", "203.0.113.12"),
                e("10:12:09", "up_timeout", "/search", "192.0.2.150")],
        prompt="The booking site was slow between 9 and 10 this morning and I have to write it up for the incident "
               "review. From the attached nginx error log, how many errors of each kind happened in that hour?"),
    "005": dict(
        what="no refused connections at all: resets and buffering notes mention upstream, client timeouts are timeouts",
        host="media.okafor-studio.ng", day="2026/12/03",
        events=[e("11:02:33", "buffered", "/videos/reel-2026.mp4", "102.89.12.4"),
                e("11:05:10", "buffered", "/videos/reel-2026.mp4", "105.112.9.80"),
                e("11:20:48", "client_timeout", "/", "102.89.40.17"),
                e("11:21:02", "reset", "/api/thumbnails/88", "102.89.40.17"),
                e("11:40:19", "client_timeout", "/", "41.190.3.2"),
                e("12:03:55", "reset", "/api/thumbnails/90", "105.112.9.80"),
                e("12:30:27", "bigbody", "/api/upload", "41.190.3.2", "POST")],
        prompt="Is our backend refusing connections? Users are complaining about the media site and someone said "
               "the app server keeps refusing. I've attached the nginx error log. Can you count up what kinds of "
               "errors are actually in there?"),
}
VERIFIER = '''"""Use case {case} of web-log-parser: {what}."""

from weblog import answer, check_answer

{window_comment}EXPECTED = answer("{case}", "error.log"{window})


def check(run):
    return check_answer(run, EXPECTED)
'''


def misread(case, spec, how):
    saved = weblog.categorize_error
    if how == "upstream first":
        weblog.categorize_error = lambda m: "upstream_error" if "upstream" in m.lower() else saved(m)
    since, until = spec.get("window", (None, None))
    if how == "window edges flipped":
        since = since and since[:-1] + "1"
        until = until and until[:-1] + "1"
    try:
        if how == "error level only":
            keep = [line for line in (weblog.FILES / case / "error.log").read_text().splitlines() if "[error]" in line]
            (weblog.FILES / case / "only.log").write_text("\n".join(keep) + "\n")
            try:
                return answer(case, "only.log", since, until)
            finally:
                (weblog.FILES / case / "only.log").unlink()
        return answer(case, "error.log", since, until)
    finally:
        weblog.categorize_error = saved


for case, spec in CASES.items():
    folder = TASK / "use-cases" / "files" / case
    folder.mkdir(parents=True, exist_ok=True)
    text = log(spec["host"], spec["day"], spec["events"])
    assert all(weblog.ERROR_RE.match(line) for line in text.splitlines())
    (folder / "error.log").write_text(text, encoding="utf-8")
    body = {"prompt": spec["prompt"], "verifier": f"verifiers/verifier_{case}.py",
            "files": {"error.log": f"use-cases/files/{case}/error.log"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2) + "\n", encoding="utf-8")
    window, comment = "", ""
    if "window" in spec:
        since, until = spec["window"]
        window = f", since={since!r}" + (f", until={until!r}" if until else "")
        comment = "# The time window as the prompt states it, in the log's own clock.\n"
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(
        VERIFIER.format(case=case, what=spec["what"], window=window.replace("'", '"'), window_comment=comment),
        encoding="utf-8")
    right = misread(case, spec, None)
    print(case, right)
    for how in ("upstream first", "window edges flipped", "error level only"):
        wrong = misread(case, spec, how)
        if wrong != right:
            print("   ", how, [w for w, r in zip(wrong, right) if w != r])
