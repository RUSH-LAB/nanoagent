"""Writes browsing-retry-auditor's starting files (each case's run log, from the student's build_log) and checks in
code that every plausible mistake changes some case's answer. Run from the worktree with python3."""

import csv
import importlib
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path.cwd()
TASK = ROOT / "tasks/browsing-retry-auditor"
sys.path.insert(0, str(TASK / "verifiers"))

import audit  # noqa: E402
from contract import Outcome  # noqa: E402
from log import Draws, Event, build_log, canonical_state  # noqa: E402

HOSTS = {"shop.example.com": "staging.harborlinen.com", "Shop.Example.com": "Staging.HarborLinen.com", "SHOP.example.com": "STAGING.harborlinen.com"}
START = 1_764_316_800  # 2025-11-28T08:00:00Z, the runs' clock starts here


def renamed(events, seed, extras):
    """The student's events on the person's own staging host; with ``extras``, some URLs also carry a fragment or
    a referrer/campaign parameter, as their own agent's links do (the canonical state is unchanged)."""
    draws = Draws(seed + 7_000_000)
    out = []
    for event in events:
        scheme, rest = event.url.split("://", 1)
        host, _, tail = rest.partition("/")
        url = re.sub(r"ts=\d+", f"ts={START + 8 * event.step}", f"{scheme}://{HOSTS[host]}/{tail}")
        if extras:
            roll = draws.below(6)
            if roll == 0:
                url += f"&ref={draws.pick(('home', 'nav', 'email'))}"
            elif roll == 1:
                url += f"&utm_campaign={draws.pick(('winter-sale', 'restock'))}"
            elif roll == 2:
                url += draws.pick(("#reviews", "#top", "#main"))
        assert canonical_state(url) == canonical_state(event.url).replace("shop.example.com", "staging.harborlinen.com")
        out.append(Event(event.step, url, event.action, event.outcome))
    return out


def stamp(step, seconds):
    total = START + seconds
    day, rest = divmod(total, 86400)
    return f"2025-11-28T{rest // 3600:02d}:{rest % 3600 // 60:02d}:{rest % 60:02d}.{(step * 137) % 1000:03d}Z"


def write_jsonl(events, path, run_id, crashed=False):
    lines = [{"event": "run_start", "time": stamp(0, 0), "run_id": run_id, "agent": "shopper-v3", "model": "local", "start_url": "https://staging.harborlinen.com/"}]
    seconds = 0
    for event in events:
        seconds += 4 + event.step % 5
        lines.append({"event": "llm_call", "time": stamp(event.step, seconds), "step": event.step, "tokens_in": 1800 + 37 * event.step, "tokens_out": 41 + event.step % 17})
        seconds += 2
        record = {"event": "action", "time": stamp(event.step, seconds), "step": event.step, "url": event.url, "action": event.action}
        record["status"] = "ok" if event.outcome is Outcome.OK else "error"
        if event.outcome is Outcome.FAIL:
            record["error"] = ("TimeoutError: element not clickable after 10000ms", "ElementNotFound", "HTTP 500")[event.step % 3]
        lines.append(record)
    if crashed:
        lines.append({"event": "crash", "time": stamp(0, seconds + 3), "error": "BrowserClosed: Target page, context or browser has been closed"})
    else:
        lines.append({"event": "run_end", "time": stamp(0, seconds + 3), "steps": len(events)})
    path.write_text("".join(json.dumps(line) + "\n" for line in lines), encoding="utf-8")


def write_text(events, path):
    out, seconds = ["2025-11-28 08:00:00,000 INFO starting shopper-v3 against https://staging.harborlinen.com/"], 0
    for event in events:
        seconds += 5 + event.step % 4
        clock = f"2025-11-28 {8 + seconds // 3600:02d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d},{(event.step * 211) % 1000:03d}"
        out.append(f"{clock} DEBUG [step {event.step}] planner chose {event.action}")
        if event.outcome is Outcome.OK:
            out.append(f"{clock} INFO [step {event.step}] {event.action} on {event.url} -> OK")
        else:
            error = ("TimeoutError", "ElementNotFound", "StaleElementReference")[event.step % 3]
            out.append(f"{clock} WARNING [step {event.step}] {error} while running {event.action}")
            out.append(f"{clock} INFO [step {event.step}] {event.action} on {event.url} -> FAILED ({error})")
    out.append(f"2025-11-28 {8 + (seconds + 4) // 3600:02d}:{(seconds + 4) % 3600 // 60:02d}:{(seconds + 4) % 60:02d},000 INFO finished after {len(events)} steps")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def write_csv(events, path):
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(["Step", "Timestamp", "Page URL", "Action", "Result", "Duration (ms)"])
    seconds = 0
    for event in events:
        seconds += 3 + event.step % 6
        writer.writerow(
            [event.step, stamp(event.step, seconds), event.url, event.action, "Success" if event.outcome is Outcome.OK else "Failure", 300 + (event.step * 89) % 9000]
        )
    path.write_text(buffer.getvalue(), encoding="utf-8")


# case: (seed, how many events (None: all), extras, format, file name)
CASES = {
    "001": (11, None, False, "jsonl", "run-2025-11-28.jsonl"),
    "002": (23, None, True, "text", "shopper.log"),
    "003": (281, 32, False, "jsonl", "run-2025-11-28-0915.jsonl"),
    "004": (41, None, True, "csv", "run_4471_export.csv"),
    "005": (100, None, True, "jsonl", "trace.jsonl"),
}


def events_for(case, seed, count, extras):
    events = list(build_log(seed))
    if count:
        events = events[:count]
    return renamed(events, seed, extras)


def write(cases):
    for case, (seed, count, extras, form, name) in cases.items():
        folder = TASK / "use-cases/files" / case
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.iterdir():
            old.unlink()
        events = events_for(case, seed, count, extras)
        path = folder / name
        if form == "jsonl":
            write_jsonl(events, path, f"run-{seed:06d}", crashed=bool(count))
        elif form == "text":
            write_text(events, path)
        else:
            write_csv(events, path)


# ---- mistakes ---------------------------------------------------------------------------------------------
NOISE = {"sid", "session", "ts", "t", "ad", "ad_id", "utm_source", "utm_campaign", "ref"}


def canon(url, lower_host=True, strip_slash=True, noise=NOISE, sort=True, keep_params=True, keep_fragment=False):
    rest = url.split("://", 1)[1]
    if not keep_fragment:
        rest = rest.split("#", 1)[0]
    location, _, query = rest.partition("?")
    host, _, path = location.partition("/")
    path = "/" + path.lower()
    if strip_slash:
        path = path.rstrip("/") or "/"
    kept = [part for part in query.split("&") if part and part.split("=", 1)[0].lower() not in noise] if keep_params else []
    if sort:
        kept = sorted(kept)
    return (host.lower() if lower_host else host) + path + ("?" + "&".join(kept) if kept else "")


def count(events, key, how):
    failed, counts, last = set(), {}, {}
    for event in sorted(events, key=lambda event: event.step):
        pair = (key(event.url), event.action)
        if how in ("all", "inclusive") and pair in failed:
            counts[pair] = counts.get(pair, 0) + 1
        if how == "fails" and pair in failed and event.outcome is Outcome.FAIL:
            counts[pair] = counts.get(pair, 0) + 1
        if how == "after-fail" and last.get(pair) is Outcome.FAIL:
            counts[pair] = counts.get(pair, 0) + 1
        if event.outcome is Outcome.FAIL:
            failed.add(pair)
        last[pair] = event.outcome
    if how == "inclusive":
        counts = {pair: counts.get(pair, 0) + 1 for pair in failed}
    return [f"{state} | {action} | {n}" for (state, action), n in sorted(counts.items()) if n > 0] or ["none"]


MISTAKES = {
    "host case kept": (lambda url: canon(url, lower_host=False), "all"),
    "trailing slash kept": (lambda url: canon(url, strip_slash=False), "all"),
    "noise kept": (lambda url: canon(url, noise=set()), "all"),
    "only sid and ts dropped": (lambda url: canon(url, noise={"sid", "ts"}), "all"),
    "ad and utm kept, ref dropped": (lambda url: canon(url, noise={"sid", "ts", "ref", "session", "t"}), "all"),
    "parameters unsorted": (lambda url: canon(url, sort=False), "all"),
    "every parameter dropped": (lambda url: canon(url, keep_params=False), "all"),
    "fragment kept": (lambda url: canon(url, keep_fragment=True), "all"),
    "only later failures counted": (canon, "fails"),
    "only attempts right after a failure counted": (canon, "after-fail"),
    "the first failure counted too": (canon, "inclusive"),
}


def case_events(case):
    seed, count_, extras, form, name = CASES[case]
    path = TASK / "use-cases/files" / case / name
    return {"jsonl": audit.jsonl_events, "text": audit.text_events, "csv": audit.csv_events}[form](path)


def report():
    right = {case: importlib.import_module(f"verifier_{case}").EXPECTED for case in CASES}
    for case, lines in right.items():
        print(case, len(case_events(case)), "events", *lines, sep="\n  ")
    failed = []
    for name, (key, how) in MISTAKES.items():
        changed = [case for case in CASES if count(case_events(case), key, how) != right[case]]
        print(f"{name}: changes {changed}")
        failed += [] if changed else [name]
    assert not failed, failed


if __name__ == "__main__":
    write(CASES)
    report()
