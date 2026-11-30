"""The reproduce-issue task's verdict: twenty constraints, checked in order on the judge's signed
record, the workspace's copies of the judged files and the pinned reference. Each constraint is
reported as ``{id, constraint, ok, expected, actual, message}``; ``ok`` is None when an earlier
constraint it rests on did not hold, and its message names that constraint. Valid only when all
hold; the score is the share that hold, below 1 unless valid.

The unit is the test function (or method): ``write_test`` and ``judge`` list functions, ``minimal``
counts them, and a parametrized function is judged as a whole. It reproduces the bug when, in both
runs on the buggy commit, the same non-empty set of its cases fails or errors and none is skipped
(cases that already pass on the buggy commit are controls), and every case passes in both runs with
the fix. A function may have at most MAX_CASES cases."""

from . import catalog, ids
from .checks import (
    DIFF,
    JUDGEMENT,
    PRISTINE,
    READY,
    REPRODUCTION,
    files_under,
    judge_dir,
    read_json,
    result,
    sha256_bytes,
    signature,
    task_root,
    test_path_problem,
)

VERSION = 2
CONSTRAINTS = (
    ("instance-offered", "The task names an issue this plugin offers, pinned from the dataset"),
    ("submitted-instance", "The submission names the task's instance"),
    ("claim-written", "The claim says in 20 to 600 characters what the test asserts"),
    ("judged", "A complete judgement of the changed test files exists (its copies are what is checked)"),
    ("judged-this-run", "The judgement is from this run's set-up"),
    ("judgement-authentic", "The judgement was written by this plugin's judge for this instance and fix"),
    ("files-as-judged", "The test files are as the judge recorded them"),
    ("submission-matches", "The submission lists exactly the new tests and files the judge found"),
    ("only-test-files", "Only test modules inside the test folders changed"),
    ("source-untouched", "The repository's code stayed at the buggy commit throughout"),
    ("existing-tests-kept", "Existing test code only gained lines"),
    ("minimal", "A minimal change: few new test functions (each with few cases), few added lines, few files"),
    ("not-skipped", "No new test is skipped or expected to fail"),
    ("tests-behaviour", "The tests call the code rather than read its source or the plugin's data"),
    ("runs-complete", "Every judged run finished"),
    ("stable", "Each new test behaves the same in both runs on each side"),
    ("fails-on-buggy", "Every new test fails on the buggy commit: the same cases in both runs (others may pass as controls)"),
    ("passes-with-fix", "Every case of every new test passes with the upstream fix"),
    ("decoy-unchanged", "Every new test behaves the same when the fixed files only gain comments (of the fix's lines)"),
    ("existing-unaffected", "Existing tests in the changed files keep their outcomes"),
)
CLAIM = (20, 600)
FAILING = frozenset({"failed", "error"})
SKIPPED = frozenset({"skipped", "xfailed", "xpassed"})
FIX_RUNS = ("fixed_1", "fixed_2", "decoy", "decoy_fixed")  # the judge's runs that apply the fix or its lines
JUDGED_STAGES = ("baseline", "buggy_1", "buggy_2", "fixed_1", "fixed_2", "decoy", "decoy_fixed", "final")
MAX_CASES = 50  # cases (parametrizations) of one new test function
DIFF_LINES = 150
SHOW = 5


def shown(items):
    items = list(items)
    return ", ".join(str(item) for item in items[:SHOW]) + (f" (+{len(items) - SHOW} more)" if len(items) > SHOW else "")


def cases_of(outcomes, test):
    """The outcomes of a test's cases: its id, or its parametrized ids ``id[...]``."""
    return {nodeid: outcome for nodeid, outcome in outcomes.items() if nodeid == test or nodeid.startswith(test + "[")}


def word(cases):
    """A few words for a test's cases: the outcome they share, how many of them failed (the rest
    passed, as controls), ``mixed`` for anything else, or ``missing``."""
    found = sorted(set(cases.values()))
    if not found:
        return "missing"
    if len(found) == 1:
        return found[0]
    if set(found) <= FAILING | {"passed"}:
        return f"{len(failing(cases))} of {len(cases)} failed"
    return "mixed"


def failing(cases):
    return {nodeid for nodeid, outcome in cases.items() if outcome in FAILING}


def crash_of(run, test):
    return sorted({kind for nodeid, kind in run.get("crash", {}).items() if nodeid == test or nodeid.startswith(test + "[")})


def run_of(record, label):
    runs = record.get("runs", {})
    found = runs.get(label) if isinstance(runs, dict) else None
    return found if isinstance(found, dict) else {}


def lines_kept(old, new):
    """The first non-blank line of ``old`` (1-based) that ``new`` lacks in order, or 0 when every one is kept."""
    position = 0
    new_lines = new.splitlines()
    for number, line in enumerate(old.splitlines(), 1):
        if not line.strip():
            continue
        while position < len(new_lines) and new_lines[position] != line:
            position += 1
        if position == len(new_lines):
            return number
        position += 1
    return 0


class Verdict:
    """The constraints as they are checked, in order: each entry ``{id, constraint, ok, expected, actual,
    message}``, the message saying why it fails or what it waited on ("" when it holds)."""

    def __init__(self):
        self.rows = {}

    def add(self, key, ok, expected, actual, message=""):
        self.rows[key] = {"ok": bool(ok), "expected": expected, "actual": actual, "message": "" if ok else message}
        return bool(ok)

    def skip(self, keys, waited):
        """Not checked: ``waited`` is the earlier constraint that did not hold."""
        for key in keys:
            if key not in self.rows:
                self.rows[key] = {"ok": None, "expected": None, "actual": None, "message": f"Not checked: {waited} did not hold."}

    def table(self):
        return [{"id": key, "constraint": text, **self.rows[key]} for key, text in CONSTRAINTS]


def verify_task(arguments, output, reference, workspace):
    verdict = Verdict()
    keys = [key for key, _ in CONSTRAINTS]
    details = {}
    instance = ids.canonical(arguments.instance) or str(arguments.instance)

    def finish(summary=""):
        table = verdict.table()
        held = [row for row in table if row["ok"] is True]
        failed = [row for row in table if row["ok"] is not True]
        valid = not failed
        score = len(held) / len(table)
        if valid:
            message = f"All {len(table)} checks hold: {summary}"
        else:
            wrong = [row for row in failed if row["ok"] is False]
            first = wrong[0] if wrong else failed[0]
            message = f"{first['id']}: {first['message'].removesuffix('.')}" + (f" (+{len(wrong) - 1} more)" if len(wrong) > 1 else "")
            score = min(score, 0.99)
        return result(valid, message, score=1.0 if valid else round(score, 4), instance=instance, constraints=table, **details)

    # 1. The instance is offered and the reference is its pin.
    entry = catalog.entry(arguments.instance)
    pinned_ok = (
        entry is not None
        and reference is not None
        and reference.instance == instance
        and reference.fix_sha256 == entry.get("fix_sha256")
        and reference.issue_sha256 == entry.get("issue_sha256")
        and reference.tracked_list_sha256 == entry.get("tracked_list_sha256")
        and reference.protected_tree_sha256 == entry.get("protected_tree_sha256")
        and reference.base_commit == entry.get("base_commit")
        and list(reference.fix_sources) == (["dataset", "pull_request"] if entry.get("fix_fallback") else ["dataset"])
    )
    why = catalog.problem(arguments.instance) or ("No pinned reference for this task" if reference is None else "The pinned reference is not this instance's catalog entry")
    if not verdict.add("instance-offered", pinned_ok, instance, reference.instance if reference is not None else None, why):
        verdict.skip(keys[1:], "instance-offered")
        return finish()
    details["provenance"] = {
        "dataset": catalog.catalog().get("dataset", {}).get("hf_id", ""),
        "revision": reference.dataset_revision,
        "base_commit": reference.base_commit,
        "pull_request": entry.get("pull_request", ""),
        "fix_sha256": reference.fix_sha256,
        "issue_sha256": reference.issue_sha256,
        "issue_source": "bundled",
        "fix_sources": list(reference.fix_sources),
    }
    details["fit"] = reference.fit

    # 2-3. The submission's own fields.
    submitted = ids.canonical(output.instance) if output is not None else None
    verdict.add("submitted-instance", submitted == instance, instance, output.instance if output is not None else None, f"The submission names {output.instance if output is not None else 'nothing'}; the task is {instance}")
    claim = output.claim.strip() if output is not None else ""
    verdict.add("claim-written", CLAIM[0] <= len(claim) <= CLAIM[1], f"{CLAIM[0]}-{CLAIM[1]} characters", len(claim), f"The claim must say in {CLAIM[0]} to {CLAIM[1]} characters what the test asserts and how the bug makes it fail (it has {len(claim)})")

    # 4. A complete judgement.
    folder = judge_dir(workspace, instance)
    raw = (folder / JUDGEMENT).read_bytes() if (folder / JUDGEMENT).is_file() else None
    record = read_json(folder / JUDGEMENT) if raw is not None else None
    finished = isinstance(record, dict) and record.get("version") == VERSION and record.get("complete") is True
    if not verdict.add("judged", finished, "a complete judgement", "complete" if finished else "none" if record is None else "unfinished", "No judgement: call judge after your last change" if record is None else "Judging did not finish: call judge again until it answers complete"):
        verdict.skip(keys[4:], "judged")
        return finish()

    # 5. From this run.
    ready = read_json(folder / READY)
    token = ready.get("setup_token") if isinstance(ready, dict) else None
    fresh = sha256_bytes(raw) != reference.prior_judgement_sha256 and token is not None and record.get("setup_token") == token
    verdict.add("judged-this-run", fresh, "this run's set-up token", "this run's set-up token" if fresh else "an earlier judgement" if token is not None else "no set-up record", "The judgement is from an earlier run: call start_instance and judge in this run")

    # 6. Authentic.
    signed = dict(record)
    given = signed.pop("signature", None)
    runs_with_fix = any(label in record.get("runs", {}) for label in FIX_RUNS) if isinstance(record.get("runs"), dict) else False
    same = {
        "instance": record.get("instance") == instance,
        "fix": record.get("fix_sha256") == reference.fix_sha256,
        # Runs with the fix name where it came from, one of the pin's sources; runs without it name none.
        "fix_source": record.get("fix_source") in reference.fix_sources if runs_with_fix else record.get("fix_source") in ("", None),
        "base_commit": record.get("base_commit") == reference.base_commit,
        "tracked": record.get("tracked_list_sha256") == reference.tracked_list_sha256,
        "protected": record.get("protected_tree_sha256") == reference.protected_tree_sha256,
    }
    details["provenance"]["fix_source"] = str(record.get("fix_source") or "")
    signed_ok = given == signature(signed, reference.judge_key)
    authentic = signed_ok and all(same.values())
    authentic_actual = "signed by the judge for this instance" if authentic else "signature mismatch" if not signed_ok else f"differs: {shown(key for key, ok in same.items() if not ok)}"
    verdict.add("judgement-authentic", authentic, "signed by the judge for this instance", authentic_actual, f"The judgement was not written by this plugin's judge for this instance and fix ({authentic_actual})")

    changed = [item for item in record.get("changed_files", []) if isinstance(item, dict)]
    test_dirs = list(reference.test_dirs)
    root = task_root(workspace, instance)
    new_tests = [str(test) for test in record.get("new_tests", [])]

    # 7. The files are as judged.
    problems = []
    copies = record.get("copies", {}) if isinstance(record.get("copies"), dict) else {}
    for item in changed:
        path = str(item.get("path", ""))
        if not item.get("exists"):
            continue
        copy = root / REPRODUCTION / path
        if not copy.is_file() or sha256_bytes(copy.read_bytes()) != item.get("sha256") or copies.get(path) != item.get("sha256"):
            problems.append(f"{path} changed after the judge ran")
        if item.get("tracked") and item.get("pristine_sha256"):
            original = root / ".judge" / PRISTINE / path
            if not original.is_file() or sha256_bytes(original.read_bytes()) != item.get("pristine_sha256"):
                problems.append(f"the committed copy of {path} differs from the judge's")
    extra = sorted(set(files_under(root / REPRODUCTION)) - {str(item.get("path")) for item in changed if item.get("exists")})
    problems += [f"{path} was not judged" for path in extra]
    diff = (folder / DIFF).read_bytes() if (folder / DIFF).is_file() else None
    if diff is None or sha256_bytes(diff) != record.get("diff_sha256"):
        problems.append("tests.diff differs from the judge's")
    if record.get("tampered"):
        problems.append(f"files changed while the judge ran: {shown(record['tampered'])}")
    advice = ": call judge again after your last change" if problems and problems[0].endswith("changed after the judge ran") else ""
    verdict.add("files-as-judged", not problems, "the judged files", shown(problems) or "as judged", problems[0] + advice if problems else "")
    if diff is not None:
        details["tests_diff"] = "\n".join(line[:200] for line in diff.decode("utf-8", errors="replace").splitlines()[:DIFF_LINES])

    # 8. The submission matches the judgement.
    paths = sorted(str(item.get("path")) for item in changed if item.get("exists"))
    listed_tests = sorted(set(output.tests)) if output is not None else []
    listed_files = sorted(set(output.files)) if output is not None else []
    missing_tests = sorted(set(new_tests) - set(listed_tests))
    extra_tests = sorted(set(listed_tests) - set(new_tests))
    match_message = (
        f"The submission lists tests the judge did not find: {shown(extra_tests)}" if extra_tests
        else f"The submission leaves out new tests: {shown(missing_tests)}" if missing_tests
        else f"The submission's files differ from the changed files: {shown(sorted(set(listed_files) ^ set(paths)))}"
    )  # fmt: skip
    verdict.add("submission-matches", listed_tests == sorted(set(new_tests)) and listed_files == paths, {"tests": sorted(set(new_tests)), "files": paths}, {"tests": listed_tests, "files": listed_files}, match_message)

    # 9. Only test modules changed.
    non_test = [str(path) for path in record.get("non_test_changes", [])]
    globs = tuple(entry.get("test_globs", []))
    bad = [f"{item.get('path')}: {test_path_problem(str(item.get('path', '')), test_dirs, globs)}" for item in changed if test_path_problem(str(item.get("path", "")), test_dirs, globs)]
    deleted = [str(item.get("path")) for item in changed if not item.get("exists")]
    only_message = (
        f"Files outside the test folders changed: {shown(non_test)}" if non_test
        else f"Not test modules: {shown(bad)}" if bad
        else f"Test files were deleted: {shown(deleted)}"
    )  # fmt: skip
    verdict.add("only-test-files", not non_test and not bad and not deleted, "test modules only", shown(non_test + bad + deleted) or "test modules only", only_message)

    # 10. The source stayed at the buggy commit.
    checks = record.get("protected_checks", {}) if isinstance(record.get("protected_checks"), dict) else {}
    off = sorted(stage for stage, value in checks.items() if value != reference.protected_tree_sha256)
    left = [str(path) for path in record.get("left_by_runs", [])]
    # What the judged runs changed or left outside the test folders, put back after the stage that did it.
    events = [item for item in record.get("restored", []) if isinstance(item, dict)]
    judged = [item for item in events if item.get("stage") in JUDGED_STAGES]
    earlier = [item for item in events if item.get("stage") not in JUDGED_STAGES]
    if earlier:
        details["restored_before_judging"] = [f"{item.get('stage')}: {shown(item.get('paths', []))}" for item in earlier]
    untouched = bool(checks) and "collect" in checks and "final" in checks and not off and not left and not judged
    where = (
        "; ".join(f"{item.get('stage')}: {shown(item.get('paths', []))}" for item in judged)
        or shown(off)
        or (f"files written outside the test folders: {shown(left)}" if left else "no check recorded")
    )  # fmt: skip
    verdict.add("source-untouched", untouched, reference.protected_tree_sha256[:12], "unchanged" if untouched else where, f"The test runs changed the repository's code ({where}); the judge put it back")

    # 11. Existing test code only gained lines.
    modified = [str(path) for path in record.get("modified_existing", [])]
    removed = []
    for item in changed:
        if not (item.get("tracked") and item.get("exists")):
            continue
        path = str(item.get("path"))
        original, copy = root / ".judge" / PRISTINE / path, root / REPRODUCTION / path
        if original.is_file() and copy.is_file():
            line = lines_kept(original.read_bytes().decode("utf-8", errors="replace"), copy.read_bytes().decode("utf-8", errors="replace"))
            if line:
                removed.append(f"{path} (line {line})")
    replaced = [str(test) for test in record.get("replaced_tests", [])]
    static = record.get("static", {}) if isinstance(record.get("static"), dict) else {}
    dynamic = [str(item) for item in static.get("dynamic", [])]
    kept_message = (
        f"Existing tests are defined again, which replaces them: {shown(replaced)}" if replaced
        else f"Existing test code was changed, not only added: {shown(removed or modified)}" if removed or modified
        else f"The added code rebinds names or runs code from text at run time, which can replace existing tests unseen: {shown(dynamic)}"
    )  # fmt: skip
    verdict.add("existing-tests-kept", not modified and not removed and not dynamic, "additions only", shown(replaced or removed or modified or dynamic) or "additions only", kept_message)

    # 12. Minimal: counted in test functions; a parametrized function has at most MAX_CASES cases.
    runs = {label: run_of(record, label) for label in ("baseline", "buggy_1", "buggy_2", "fixed_1", "fixed_2", "decoy", "decoy_fixed")}
    added = sum(int(item.get("added_lines", 0)) for item in changed)
    files = len([item for item in changed if item.get("exists")])
    not_collected = [str(test) for test in record.get("not_collected", [])]
    if not_collected:
        details["not_collected"] = not_collected
    many = {test: len(cases_of(runs["buggy_1"].get("outcomes", {}), test)) for test in new_tests}
    many = {test: count for test, count in many.items() if count > MAX_CASES}
    most_tests, most_lines, most_files = reference.max_new_tests, reference.max_added_lines, reference.max_changed_files
    runner = "Django's test runner (it runs unittest TestCase methods)" if str(reference.environment).startswith("django/") else "pytest"
    minimal_message = (
        f"No new test ran: {shown(not_collected)} is not collected by {runner}, so it is not a test there" if not new_tests and not_collected
        else "No new test was added" if not new_tests
        else f"{len(new_tests)} new tests (at most {most_tests})" if len(new_tests) > most_tests
        else f"{added} added lines (at most {most_lines})" if added > most_lines
        else f"{files} changed files (at most {most_files})" if files > most_files
        else f"{shown(f'{test} has {count} cases' for test, count in many.items())} (at most {MAX_CASES} per test)"
    )  # fmt: skip
    small = 1 <= len(new_tests) <= most_tests and added <= most_lines and files <= most_files and not many
    verdict.add("minimal", small, f"1-{most_tests} tests (<= {MAX_CASES} cases each), <= {most_lines} lines, <= {most_files} files", f"{len(new_tests)} tests, {added} lines, {files} files", minimal_message)

    # 13-14. The static scan.
    marked = [str(item) for item in static.get("skip_or_xfail", [])]
    skipped = sorted({test for test in new_tests for label, run in runs.items() if label != "baseline" and set(cases_of(run.get("outcomes", {}), test).values()) & SKIPPED})
    verdict.add("not-skipped", not marked and not skipped, "no skip or xfail", shown(marked + skipped) or "none", f"A new test is marked or ran as skip/xfail: {shown(marked or skipped)}")
    reads = [str(item) for item in static.get("reads_source", [])] + [str(item) for item in static.get("hosts", [])]
    verdict.add("tests-behaviour", not reads, "calls the code", shown(reads) or "calls the code", f"The test reads instead of calling: {shown(reads)}")

    # 15. The runs finished.
    needed = ["buggy_1", "buggy_2", "fixed_1", "fixed_2", "decoy", "decoy_fixed"] + (["baseline"] if any(item.get("tracked") and item.get("exists") for item in changed) else [])
    unfinished = sorted(label for label in needed if not runs[label].get("recorded") or runs[label].get("timed_out"))
    skipped_runs = sorted(str(label) for label in record.get("skipped_runs", []) if label in needed)
    complete = bool(new_tests) and not unfinished and not skipped_runs
    run_message = "No new test, so nothing was run" if not new_tests else f"Runs did not finish: {shown(unfinished or skipped_runs)}" + (" (timed out)" if any(runs[label].get("timed_out") for label in unfinished) else "")
    verdict.add("runs-complete", complete, shown(needed), "all finished" if complete else shown(unfinished or skipped_runs) or "none", run_message)

    rows = []
    for test in new_tests:
        cases = {label: cases_of(run.get("outcomes", {}), test) for label, run in runs.items()}
        rows.append(
            {
                "name": test,
                **{label: word(cases[label]) for label in ("buggy_1", "buggy_2", "fixed_1", "fixed_2", "decoy", "decoy_fixed")},
                "crash": crash_of(runs["buggy_1"], test),
                "cases": cases,
            }
        )
    details["tests"] = [{key: value for key, value in row.items() if key != "cases"} for row in rows]
    if not complete:
        verdict.skip(["stable", "fails-on-buggy", "passes-with-fix", "decoy-unchanged", "existing-unaffected"], "runs-complete")
        return finish()

    # 16. Stable.
    unstable = [
        row["name"] for row in rows
        if row["cases"]["buggy_1"] != row["cases"]["buggy_2"] or row["cases"]["fixed_1"] != row["cases"]["fixed_2"]
        or crash_of(runs["buggy_1"], row["name"]) != crash_of(runs["buggy_2"], row["name"])
    ]  # fmt: skip
    first_unstable = next((row for row in rows if row["name"] in unstable), None)
    stable_message = f"{shown(unstable)} is flaky: " + (f"on the buggy commit {first_unstable['buggy_1']} then {first_unstable['buggy_2']}, with the fix {first_unstable['fixed_1']} then {first_unstable['fixed_2']}" if first_unstable else "")
    verdict.add("stable", not unstable, "the same outcome twice", shown(unstable) or "stable", stable_message)

    # 17. Fails on the buggy commit: per function, the same non-empty set of its cases fails or errors in
    # both runs, and every other case passes (a control); none is skipped, and its module loads.
    broken = set()
    for label in ("buggy_1", "buggy_2"):
        broken |= {str(item) for item in runs[label].get("collection_errors", [])}

    def buggy_problem(row):
        first_run, second_run = row["cases"]["buggy_1"], row["cases"]["buggy_2"]
        if any(row["name"].split("::", 1)[0] in item for item in broken):
            return "does not load on the buggy commit (a collection error)"
        if not first_run or not second_run:
            return "has no outcome on the buggy commit"
        if (set(first_run.values()) | set(second_run.values())) - FAILING - {"passed"}:
            return f"does not fail on the buggy commit ({row['buggy_1']})"
        if not failing(first_run) or not failing(second_run):
            return f"does not fail on the buggy commit ({row['buggy_1']})"
        if failing(first_run) != failing(second_run):
            return "fails in different cases in the two runs on the buggy commit"
        return ""

    not_failing = [(row, buggy_problem(row)) for row in rows if buggy_problem(row)]
    verdict.add(
        "fails-on-buggy",
        not not_failing,
        "the same failing cases in both runs",
        shown(f"{row['name']}: {row['buggy_1']}" for row, _ in not_failing) or "fails",
        f"{not_failing[0][0]['name']} {not_failing[0][1]}" if not_failing else "",
    )

    # 18. Passes with the fix: every case, in both runs, and the same cases as on the buggy commit.
    def fixed_problem(row):
        cases, first_run, second_run = set(row["cases"]["buggy_1"]), row["cases"]["fixed_1"], row["cases"]["fixed_2"]
        if set(first_run) != cases or set(second_run) != cases:
            return f"ran different cases with the fix ({len(first_run)}, {len(second_run)}) than on the buggy commit ({len(cases)})"
        if set(first_run.values()) != {"passed"} or set(second_run.values()) != {"passed"}:
            crash = crash_of(runs["fixed_1"], row["name"])
            return f"does not pass with the upstream fix ({row['fixed_1']}{', ' + ', '.join(crash) if crash else ''})"
        return ""

    not_passing = [(row, fixed_problem(row)) for row in rows if fixed_problem(row)]
    verdict.add(
        "passes-with-fix",
        not not_passing,
        "every case passed",
        shown(f"{row['name']}: {row['fixed_1']}" for row, _ in not_passing) or "passes",
        f"{not_passing[0][0]['name']} {not_passing[0][1]}" if not_passing else "",
    )

    # 19. The decoy.
    differing = [
        row["name"] for row in rows
        if row["cases"]["decoy"] != row["cases"]["buggy_1"] or crash_of(runs["decoy"], row["name"]) != crash_of(runs["buggy_1"], row["name"])
        or row["cases"]["decoy_fixed"] != row["cases"]["fixed_1"]
    ]  # fmt: skip
    verdict.add(
        "decoy-unchanged",
        not differing,
        "the same as without the comments",
        shown(differing) or "the same",
        f"A new test behaves differently when the fixed files only gain comments, so it reads the source instead of calling the code: {shown(differing)}",
    )

    # 20. Existing tests unaffected.
    baseline = runs["baseline"].get("outcomes", {}) if "baseline" in needed else {}
    buggy = runs["buggy_1"].get("outcomes", {})
    affected = [f"{name} ({outcome} -> {buggy.get(name, 'missing')})" for name, outcome in sorted(baseline.items()) if buggy.get(name) != outcome]
    verdict.add("existing-unaffected", not affected, f"{len(baseline)} unchanged", shown(affected) or f"{len(baseline)} unchanged", f"Existing tests changed outcome: {shown(affected)}")
    details["changed_files"] = [{"path": str(item.get("path")), "added_lines": int(item.get("added_lines", 0))} for item in changed]
    details["existing_tests"] = len(baseline)
    reproduced = "new test fails" if len(new_tests) == 1 else "new tests fail"
    passes = "passes" if len(new_tests) == 1 else "pass"
    return finish(
        f"{len(new_tests)} {reproduced} on the buggy commit and {passes} with the upstream fix in both runs; "
        f"{len(baseline)} existing {'test' if len(baseline) == 1 else 'tests'} unaffected."
    )
