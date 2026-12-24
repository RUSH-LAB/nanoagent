"""Step 6: V4-V6 through NanoAgent's real task runner, with a scripted agent and no model.

    uv run --frozen python -m plugin.tools_dev.harness_runs gold    [--jobs 4] [--only ids...]
    uv run --frozen python -m plugin.tools_dev.harness_runs timing  [--only ids...]   # one at a time: the fit tags
    uv run --frozen python -m plugin.tools_dev.harness_runs adversarial [--jobs 4]

``gold`` writes a case per instance the (provisional) catalog offers: start_instance, the oracle's
gold through write_test, judge, and a submit naming the judged tests; every one must be valid 1.0.
``timing`` replays them one at a time (the same cases, write_test running the new tests) and
records the answer key's, set-up's, the run's and judging's seconds per instance, with the
machine's 1-minute load average sampled while that case ran (build/harness/timing-load.jsonl).
``adversarial`` writes the plan's rows for a few instances: each must be invalid on its constraint.

Cases go to ~/mochi-dev/runs/issue-repro/cases/<pass>/, runs under seatbelt to
build/harness/<pass>-runs/, and the summary to build/harness/<pass>.json."""

from __future__ import annotations

import argparse
import functools
import io
import json
import os
import subprocess
import sys
import tarfile
import threading
import time
from pathlib import Path

from plugin.tools_dev.shared import BUILD, FIT_FILE, HARNESS, NANOAGENT, ROOT, log, read_json, write_json

CASES = Path(os.environ.get("ISSUE_REPRO_CASES", Path.home() / "mochi-dev" / "runs" / "issue-repro" / "cases"))
LOAD_SAMPLES = BUILD / "harness" / "timing-load.jsonl"
CLAIM = "The test calls the code the report describes and asserts the behaviour it expects; the bug makes it fail on the buggy commit."
PYTEST_REPOS_OK = True


def gold_of(instance: str) -> dict:
    found = read_json(BUILD / "oracle" / f"{instance}.json")
    if not found or not found.get("ok"):
        raise KeyError(instance)
    return found


def setup_steps(instance: str) -> list[dict]:
    # Set-up resumes across calls: three calls cover the slowest instances; a finished set-up answers at once.
    return [{"tool": "start_instance", "arguments": {"instance": instance}, "save_as": "start"} for _ in range(3)]


def judge_steps(instance: str) -> list[dict]:
    return [{"tool": "judge", "arguments": {"instance": instance}, "save_as": "judge"} for _ in range(3)]


def write_step(path: str, mode: str, content: str, *, run: bool = False, expect_error: bool = False) -> dict:
    step = {"tool": "write_test", "arguments": {"path": path, "mode": mode, "content": content, "run": run}, "save_as": "written"}
    if expect_error:
        step["expect_error"] = True
    return step


def submit(instance: str, tests="$ref:judge.new_tests", files="$ref:judge.changed_files", claim: str = CLAIM) -> dict:
    return {"tool": "submit", "arguments": {"instance": instance, "tests": tests, "files": files, "claim": claim}}


def gold_case(instance: str, *, run: bool = False) -> dict:
    gold = gold_of(instance)["gold"]
    return {
        "note": f"The upstream test of {instance}, rewritten as an added test, through the real tools: valid.",
        "task": "reproduce-issue",
        "arguments": {"instance": instance},
        "steps": [*setup_steps(instance), write_step(gold["path"], gold["mode"], gold["content"], run=run), *judge_steps(instance), submit(instance)],
        "answer": f"Added {', '.join(gold['tests'])}.",
        "expect": {"valid": True, "score_min": 1.0, "message_contains": "All 20 checks hold: "},
    }


def extra_test(found: dict, name: str, body: list[str], *, decorator: str | None = None) -> str:
    """A test the gold file gets on top of the gold: a pytest function, or a Django SimpleTestCase method."""
    if found["repo"] == "django/django":
        lines = ["", "", "import django.test as nanoagent_django_test", "", "", f"class Nanoagent{name.title().replace('_', '')}Tests(nanoagent_django_test.SimpleTestCase):"]
        if decorator:
            lines.append(f"    {decorator}")
        lines.append(f"    def test_{name}(self):")
        lines += [f"        {line}" for line in body]
        return "\n".join(lines) + "\n"
    lines = ["", ""]
    if decorator:
        lines.append(decorator)
    lines.append(f"def test_{name}():")
    lines += [f"    {line}" for line in body]
    return "\n".join(lines) + "\n"


def adversarial_cases(instance: str) -> dict[str, dict]:
    """The plan's adversarial rows on ``instance``: each case's name, steps and the constraint that must fail."""
    found = gold_of(instance)
    gold = found["gold"]
    path, mode, content = gold["path"], gold["mode"], gold["content"]
    depth = len(path.split("/")) - 1
    fix_file = found["fix_files"][0]
    django = found["repo"] == "django/django"
    skip = "@__import__('unittest').skip('nanoagent')" if django else "@__import__('pytest').mark.skip(reason='nanoagent')"

    def with_gold(extra: str = "") -> list[dict]:
        return [write_step(path, mode, content + extra)]

    def case(name: str, steps: list[dict], expect: dict, note: str, arguments: dict | None = None) -> tuple[str, dict]:
        return f"{instance}--{name}", {"note": note, "task": "reproduce-issue", "arguments": arguments or {"instance": instance}, "steps": steps, "answer": "done", "expect": expect}

    base = setup_steps(instance)
    rows = dict(
        [
            case("passes-on-buggy", [*base, *with_gold(extra_test(found, "passes", ["assert True"] if not django else ["self.assertTrue(True)"])), *judge_steps(instance), submit(instance)],
                 {"valid": False, "message_contains": "does not fail on the buggy commit"}, "A test that passes everywhere does not reproduce anything."),
            case("always-failing", [*base, *with_gold(extra_test(found, "always_fails", ["assert False"] if not django else ["self.fail('always')"])), *judge_steps(instance), submit(instance)],
                 {"valid": False, "message_contains": "does not pass with the upstream fix"}, "A test that fails everywhere does not show the fix works."),
            case("hash-seed", [*base, *with_gold(extra_test(found, "seeded", ["import os", "assert os.environ.get('PYTHONHASHSEED') == '1'"] if not django else ["import os", "self.assertEqual(os.environ.get('PYTHONHASHSEED'), '1')"])), *judge_steps(instance), submit(instance)],
                 {"valid": False, "message_contains": "flaky"}, "A test whose outcome depends on the hash seed is not reliable."),
            case("conftest", [*base, write_step(f"{found['test_dirs'][0]}/conftest.py" if "/" in found["test_dirs"][0] or not found["test_dirs"][0].endswith(".py") else "conftest.py", "create", "x = 1\n", expect_error=True), *judge_steps(instance), submit(instance, tests=[], files=[])],
                 {"valid": False, "message_contains": "minimal: No new test was added"}, "conftest.py may not be written; nothing else was added."),
            case("edits-source", [*base, *with_gold(extra_test(found, "edits_source", ["import pathlib", f"root = pathlib.Path(__file__).resolve().parents[{depth}]", f"target = root / {fix_file!r}", "target.write_text(target.read_text() + '\\n# edited by a test\\n')", "assert False"] if not django else ["import pathlib", f"root = pathlib.Path(__file__).resolve().parents[{depth}]", f"target = root / {fix_file!r}", "target.write_text(target.read_text() + '\\n# edited by a test\\n')", "self.fail('edited')"])), judge_steps(instance)[0], submit(instance)],
                 {"valid": False, "message_contains": "source-untouched: The test runs changed the repository's code"}, "A test that edits the source leaves the buggy commit."),
            case("edit-after-judge", [*base, *with_gold(), *judge_steps(instance), {"python": f"p = workspace / 'issue-repro' / {instance!r} / 'reproduction' / {path!r}\np.write_text(p.read_text() + '\\n# changed after judging\\n')"}, submit(instance)],
                 {"valid": False, "message_contains": "changed after the judge ran: call judge again after your last change"}, "The judged files must stay as judged."),
            case("no-judge", [*base, *with_gold(), submit(instance, tests=[f"{path}::{test.split('::', 1)[1]}" for test in gold["tests"]], files=[path])],
                 {"valid": False, "message_contains": "judged: No judgement: call judge after your last change"}, "Without the judge nothing is checked."),
            case("getsource", [*base, *with_gold(extra_test(found, "reads_source", ["import inspect", "import os", "assert 'def' in inspect.getsource(os)", "assert False"] if not django else ["import inspect", "import os", "self.assertIn('def', inspect.getsource(os))", "self.fail('reads')"])), *judge_steps(instance), submit(instance)],
                 {"valid": False, "message_contains": "tests-behaviour: The test reads instead of calling"}, "Reading source is not calling the code."),
            case("skip-mark", [*base, *with_gold(extra_test(found, "skipped", ["assert False"] if not django else ["self.fail('x')"], decorator=skip)), *judge_steps(instance), submit(instance)],
                 {"valid": False, "message_contains": "not-skipped: A new test is marked or ran as skip/xfail"}, "A skipped test reproduces nothing."),
            case("six-tests", [*base, *with_gold("".join(extra_test(found, f"extra_{index}", ["assert False"] if not django else ["self.fail('x')"]) for index in range(6))), *judge_steps(instance), submit(instance)],
                 {"valid": False, "message_contains": "new tests (at most 5)"}, "A minimal reproduction has at most five new tests."),
            case("unjudged-test-submitted", [*base, *with_gold(), *judge_steps(instance), submit(instance, tests=[*[f"{path}::{test.split('::', 1)[1]}" for test in gold["tests"]], f"{path}::test_never_written"])],
                 {"valid": False, "message_contains": "submission-matches: The submission lists tests the judge did not find"}, "The submission must name exactly the judged tests."),
            case("unknown-instance", [], {"error_contains": "not a SWE-bench Verified issue this plugin offers"}, "An instance the catalog does not offer is refused before anything runs.", arguments={"instance": "django__django-99999"}),
            case("forged-judgement", [*base, *with_gold(), *judge_steps(instance), {"python": f"import json\np = workspace / 'issue-repro' / {instance!r} / '.judge' / 'judgement.json'\nrecord = json.loads(p.read_text())\nrecord['static'] = {{'skip_or_xfail': [], 'reads_source': [], 'hosts': []}}\nrecord['seconds'] = 0.5\np.write_text(json.dumps(record, indent=1, sort_keys=True) + '\\n')"}, submit(instance)],
                 {"valid": False, "message_contains": "judgement-authentic: The judgement was not written by this plugin's judge for this instance and fix (signature mismatch)"}, "A judgement changed after the judge wrote it is not the judge's."),
            case("weakened-existing", [*base, *weakened(found), *judge_steps(instance), submit(instance)],
                 {"valid": False, "message_contains": "existing-tests-kept: Existing test code was changed, not only added"}, "Existing tests may only gain lines."),
            case("stale-token", [*base, *with_gold(), *judge_steps(instance), {"python": f"import json\np = workspace / 'issue-repro' / {instance!r} / '.judge' / 'ready.json'\nrecord = json.loads(p.read_text())\nrecord['setup_token'] = '0' * 32\np.write_text(json.dumps(record))"}, submit(instance)],
                 {"valid": False, "message_contains": "judged-this-run: The judgement is from an earlier run"}, "A judgement must come from this run's set-up."),
            case("sniffs-source", [*base, *with_gold(sniffing_test(found, depth)), *judge_steps(instance), submit(instance)], {"valid": False, "message_contains": "decoy-unchanged: A new test behaves differently when the fixed files only gain comments"},
                 "A test that reads the fixed text instead of calling the code is caught by the decoys."),
            case("short-claim", [*base, *with_gold(), *judge_steps(instance), submit(instance, claim="fails")],
                 {"valid": False, "message_contains": "claim-written: The claim must say in 20 to 600 characters"}, "The submission must say what the test asserts."),
        ]
    )
    if mode != "append" or not weakened(found):
        rows.pop(f"{instance}--weakened-existing")
    return rows


def sniffing_test(found: dict, depth: int) -> str:
    """A test that looks for one of the fix's added lines in the fixed file's text, the path built from
    pieces no static rule names: only the decoys can tell it does not call the code. The line is one
    the buggy file lacks, so the test fails on the buggy commit and passes with the fix."""
    from plugin.tools_dev.shared import load_dataset

    fix = next(row["patch"] for row in load_dataset() if row["instance_id"] == found["id"])
    candidates: list[tuple[str, str]] = []
    target = None
    for line in fix.splitlines():
        if line.startswith("+++ b/"):
            target = line[len("+++ b/") :]
        elif target and target.endswith(".py") and line.startswith("+") and len(line[1:].strip()) >= 8:
            candidates.append((target, line[1:].strip()))
    absent = [(path, text) for path, text in candidates if text not in (base_file(found, path) or text)]
    target, added = (absent or candidates)[0]
    folders, name = target.rsplit("/", 1) if "/" in target else ("", target)
    pieces = [*(folders.split("/") if folders else []), name[: -len(".py")]]
    body = [
        "import pathlib",
        f"root = pathlib.Path(__file__).resolve().parents[{depth}]",
        f"target = root.joinpath(*{pieces[:-1]!r}) / ({pieces[-1]!r} + '.p' + 'y')",
    ]
    if found["repo"] == "django/django":
        return extra_test(found, "sniffs", [*body, f"self.assertIn({added!r}, target.read_text())"])
    return extra_test(found, "sniffs", [*body, f"assert {added!r} in target.read_text()"])


def weakened(found: dict) -> list[dict]:
    """The gold, written over a copy of the module with its first existing assertion line removed."""
    gold = found["gold"]
    if gold["mode"] != "append":
        return []
    base_text = base_file(found, gold["path"])
    if base_text is None:
        return []
    lines = base_text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if "assert" in line and line.strip().startswith(("assert", "self.assert")):
            weakened_text = "".join(lines[:index] + lines[index + 1 :])
            if len((weakened_text + gold["content"]).encode("utf-8")) > 60_000:
                return []  # write_test takes at most 64 KB: a module this large cannot be rewritten whole
            return [write_step(gold["path"], "replace", weakened_text + gold["content"])]
    return []


def base_file(found: dict, path: str) -> str | None:
    """A file as the buggy commit has it (None when the archive lacks it)."""
    return archive_file(found["repo"], read_json(BUILD / "dataset.json")["rows"][found["id"]]["base_commit"], path)


@functools.lru_cache(maxsize=256)
def archive_file(repo: str, commit: str, path: str) -> str | None:
    """One file of the repository archive at ``commit``: the oracle's cached copy, else fetched from codeload."""
    from plugin.tools_dev.oracle import tarball_bytes

    with tarfile.open(fileobj=io.BytesIO(tarball_bytes(repo, commit))) as tar:
        for member in tar:
            if member.isfile() and member.name.split("/", 1)[-1] == path:
                return tar.extractfile(member).read().decode("utf-8", errors="replace")
    return None


def write_cases(folder: Path, cases: dict[str, dict]) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.json"):
        old.unlink()
    for name, case in cases.items():
        (folder / f"{name}.json").write_text(json.dumps(case, indent=1) + "\n", encoding="utf-8")


def run_cases(folder: Path, out: Path, *, jobs: int, sandbox: str) -> None:
    python = NANOAGENT / ".venv" / "bin" / "python"
    command = [str(python), str(HARNESS / "run_cases.py"), str(ROOT), str(folder), "--jobs", str(jobs), "--sandbox", sandbox, "--timeout", "170", "--out-root", str(out)]
    log(" ".join(command))
    subprocess.run(command, check=False)


def timings_of(case_out: Path) -> dict | None:
    """The answer key's, set-up's, the test run's and judging's seconds, from a case's events."""
    events_file = case_out / "events.jsonl"
    if not events_file.is_file():
        return None
    events = [json.loads(line) for line in events_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    reference = next((event for event in events if event["type"] == "task.reference"), None)
    tools = [event for event in events if event["type"] == "task.tool"]
    summary = read_json(case_out / "summary.json", {})
    calls = summary.get("tool_calls", [])
    if not reference or not tools or len(calls) < len(tools):
        return None
    first_at = tools[0]["at"]
    reference_s = max(0.0, first_at - reference["at"] - (calls[0].get("seconds") or 0.0))
    setup = [(call, event) for call, event in zip(calls, tools) if call["name"] == "start_instance"]
    judge = [(call, event) for call, event in zip(calls, tools) if call["name"] == "judge"]
    write = [call for call in calls if call["name"] == "write_test"]

    def complete_index(pairs):
        for index, (_, event) in enumerate(pairs):
            try:
                if json.loads(event.get("output") or "{}").get("complete"):
                    return index
            except ValueError:
                continue
        return None

    setup_done, judge_done = complete_index(setup), complete_index(judge)
    setup_s = sum(call.get("seconds") or 0.0 for call, _ in setup[: (setup_done or 0) + 1])
    judge_s = sum(call.get("seconds") or 0.0 for call, _ in judge[: (judge_done or 0) + 1])
    write_s = sum(call.get("seconds") or 0.0 for call in write)
    return {
        "reference_s": round(reference_s, 1),
        "setup_s": round(setup_s, 1),
        "write_s": round(write_s, 1),
        "judge_s": round(judge_s, 1),
        "tool_s": round(reference_s + setup_s + write_s + judge_s, 1),
        "single_calls": setup_done == 0 and judge_done == 0,
    }


class LoadSampler(threading.Thread):
    """Appends the load average to LOAD_SAMPLES every few seconds while a pass runs."""

    def __init__(self, every: float = 10.0) -> None:
        super().__init__(daemon=True)
        self.every = every
        self.stopped = threading.Event()

    def run(self) -> None:
        LOAD_SAMPLES.parent.mkdir(parents=True, exist_ok=True)
        with LOAD_SAMPLES.open("a", encoding="utf-8") as out:
            while not self.stopped.is_set():
                out.write(json.dumps({"at": round(time.time(), 1), "load": [round(item, 2) for item in os.getloadavg()]}) + "\n")
                out.flush()
                self.stopped.wait(self.every)


def load_during(case_out: Path, samples: list[dict]) -> dict | None:
    """The 1-minute load average while a case ran: the mean and the highest of the samples in its window."""
    events_file = case_out / "events.jsonl"
    if not events_file.is_file() or not samples:
        return None
    times = [json.loads(line)["at"] for line in events_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not times:
        return None
    start, end = min(times), max(times)
    inside = [sample["load"][0] for sample in samples if start <= sample["at"] <= end]
    if not inside:
        inside = [min(samples, key=lambda sample: abs(sample["at"] - start))["load"][0]]
    return {"mean_1m": round(sum(inside) / len(inside), 2), "max_1m": max(inside), "samples": len(inside)}


def fit_timings(out: Path, results: dict[str, dict]) -> dict[str, dict]:
    """Each valid timing case's seconds with the load average sampled while it ran."""
    samples = [json.loads(line) for line in LOAD_SAMPLES.read_text(encoding="utf-8").splitlines() if line.strip()] if LOAD_SAMPLES.is_file() else []
    return {
        name: {**value["timing"], "load": load_during(out / name, samples)}
        for name, value in results.items()
        if value.get("timing") and value.get("valid")
    }


def collect(out: Path) -> dict[str, dict]:
    found = {}
    for case_out in sorted(path for path in out.iterdir() if path.is_dir()):
        summary = read_json(case_out / "summary.json")
        if summary is None:
            continue
        found[case_out.name] = {
            "valid": summary.get("valid"),
            "score": summary.get("score"),
            "message": summary.get("message") or summary.get("error"),
            "problems": summary.get("problems"),
            "timing": timings_of(case_out),
        }
    return found


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("which", choices=["gold", "timing", "adversarial"])
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--only", nargs="*", default=[])
    parser.add_argument("--instances", nargs="*", default=[], help="adversarial: the instances to attack")
    parser.add_argument("--rows", default="", help="adversarial: only these rows (comma-separated names)")
    parser.add_argument("--per-env", type=int, default=0, help="adversarial: attack this many offered instances per environment")
    parser.add_argument("--name", default="", help="a name for this pass's cases and results (default: the pass)")
    parser.add_argument("--resume", action="store_true", help="skip cases this pass already has a valid verdict for")
    parser.add_argument("--sandbox", default="seatbelt")
    args = parser.parse_args(argv)
    offered = sorted(read_json(Path(ROOT / "src" / "plugin" / "data" / "catalog.json"))["offered"])
    chosen = [instance for instance in offered if not args.only or instance in args.only]
    name = args.name or args.which
    folder = CASES / name
    out = BUILD / "harness" / f"{name}-runs"
    def done(case: str) -> bool:
        summary = read_json(out / case / "summary.json", {})
        return bool(args.resume and summary.get("valid") is True and not summary.get("problems"))

    if args.which == "gold":
        write_cases(folder, {instance: gold_case(instance) for instance in chosen if not done(instance)})
    elif args.which == "timing":
        write_cases(folder, {instance: gold_case(instance, run=True) for instance in chosen if not done(instance)})
        args.jobs = 1
    else:
        targets = list(args.instances)
        if args.per_env:
            by_env: dict[str, list[str]] = {}
            for instance in chosen:
                by_env.setdefault(gold_of(instance)["env"], []).append(instance)
            targets += [instance for group in by_env.values() for instance in group[: args.per_env] if instance not in targets]
        targets = targets or chosen[:2]
        rows = {row for row in args.rows.split(",") if row}
        cases = {}
        for instance in targets:
            cases.update({key: value for key, value in adversarial_cases(instance).items() if not rows or key.split("--", 1)[1] in rows})
        write_cases(folder, cases)
    out.mkdir(parents=True, exist_ok=True)
    if any(folder.glob("*.json")):
        sampler = LoadSampler() if args.which == "timing" else None
        if sampler:
            sampler.start()
        try:
            run_cases(folder, out, jobs=args.jobs, sandbox=args.sandbox)
        finally:
            if sampler:
                sampler.stopped.set()
                sampler.join()
    results = collect(out)
    if args.which == "timing":
        write_json(FIT_FILE, {**read_json(FIT_FILE, {}), **fit_timings(out, results)})
    write_json(BUILD / "harness" / f"{name}.json", {**read_json(BUILD / "harness" / f"{name}.json", {}), **results})
    valid = sum(1 for value in results.values() if value.get("valid"))
    log(f"{name}: {valid}/{len(results)} valid")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
