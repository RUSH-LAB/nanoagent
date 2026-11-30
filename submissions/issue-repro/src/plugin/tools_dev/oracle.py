"""Step 4: the build-time oracle, V1-V3 per instance, and its gold.

    uv run --frozen python -m plugin.tools_dev.oracle [--jobs 6] [--force] [instance ids or repos...]

For every candidate instance (repositories that build C extensions are out), in a pool of workers:

- V1: the archive at the base commit fits; its file list and protected tree are hashed; the dataset
  server's copy equals the published one (build/dataset.json);
- V2: the environment's lock installs, wheels only, on this platform (the others were resolved for
  their platforms by envs.py); the repository imports;
- V3: with the upstream test patch applied, each FAIL_TO_PASS test fails on the buggy commit and
  passes with the upstream fix, twice each (hash seed 0 in order, hash seed 1 reversed);
- the gold: the upstream test rewritten as additions only (plugin.tools_dev.gold), pre-checked to
  fail on the buggy commit, pass with the fix and leave its module collecting.

Each result goes to build/oracle/<id>.json (kept between runs; --force redoes them)."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
import traceback
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path

from plugin import catalog, pythons, upstream
from plugin.catalog import Env
from plugin.common import clean_env, run, sha256_bytes, site_packages, uv_pip_install, uv_venv, venv_python
from plugin.judge import apply_patch
from plugin.pyast import collect_test_ids
from plugin.repo import (
    MAX_ARCHIVE_BYTES,
    RUNNERS_DIR,
    digests,
    extract,
    git,
    git_status,
    init_git,
    post_setup,
    pristine_bytes,
)
from plugin.testing import run_suite
from plugin.tools_dev import gold as gold_module
from plugin.tools_dev.names import base_id, map_names
from plugin.tools_dev.shared import BUILD, EXCLUDED_REPOS, env_id, load_dataset, log, read_json, write_json

ROOT_TEST_DIRS = {
    "django/django": "tests", "sphinx-doc/sphinx": "tests", "pytest-dev/pytest": "testing", "pallets/flask": "tests",
    "mwaskom/seaborn": "tests", "pylint-dev/pylint": "tests", "psf/requests": "tests",
}  # fmt: skip
RUN_CAP = 150.0
INSTANCE_BUDGET = 900.0
FAILING = {"failed", "error"}


@dataclass
class Where:
    """Where the oracle's worker keeps one checkout and its environments: what run_suite reads."""

    repo: Path
    venv: Path
    runs: Path
    home: Path


@dataclass
class What:
    framework: str
    env: Env
    extra: dict = field(default_factory=dict)


def patch_files(patch: str) -> list[str]:
    return [line[len("+++ b/") :] for line in patch.splitlines() if line.startswith("+++ b/")]


def test_dirs_of(repo: str, files: list[str]) -> list[str]:
    dirs = set()
    root = ROOT_TEST_DIRS.get(repo)
    for path in files:
        if root and (path == root or path.startswith(root + "/")):
            dirs.add(root)
        elif "/" not in path:
            dirs.add(path)  # a test module at the repository root
        else:
            dirs.add(path.rsplit("/", 1)[0])
    return sorted(dirs)


def title_of(problem: str) -> str:
    for line in problem.splitlines():
        text = line.strip().lstrip("#").strip()
        if text:
            return text[:120]
    return "(untitled)"


def tarball_bytes(repo: str, commit: str) -> bytes:
    cached = BUILD / "tarballs" / repo.replace("/", "__") / f"{commit}.tar.gz"
    if cached.is_file():
        return cached.read_bytes()
    data = upstream.tarball(f"https://codeload.github.com/{repo}/tar.gz/{commit}", timeout=180.0, max_bytes=MAX_ARCHIVE_BYTES)
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(data)
    return data


def ensure_env(env: Env, worker: Path, repo_dir: Path, timings: dict) -> Path:
    """This worker's environment for ``env``: built once, reused for every instance of it (the
    checkout always sits at the same path, so the path entries stay right)."""
    venv = worker / "venvs" / env.id.replace("/", "__")
    marker = venv / "nanoagent-oracle.json"
    lock = catalog.lock_texts()[env.locks[pythons.platform_key()]]
    wanted = {"lock": sha256_bytes(lock.encode()), "repo": str(repo_dir), "paths": list(env.path_entries)}
    if marker.is_file() and read_json(marker) == wanted:
        for runner in ("nanoagent_pytest_json.py", "nanoagent_django_runner.py"):  # always this build's runners
            shutil.copyfile(RUNNERS_DIR / runner, venv / runner)
        return venv
    started = time.perf_counter()
    # One environment per worker at a time: the others go (disk is the limit, not build time).
    for other in (worker / "venvs").glob("*") if (worker / "venvs").is_dir() else []:
        if other != venv:
            shutil.rmtree(other, ignore_errors=True)
    if venv.exists():
        shutil.rmtree(venv)
    venv.parent.mkdir(parents=True, exist_ok=True)
    python, _ = pythons.python_for(env.python, worker / "pythons")
    home = worker / "home"
    net = clean_env(home, network=True)
    uv_venv(venv, python, env=net)
    lock_file = worker / "lock.txt"
    lock_file.write_text(lock, encoding="utf-8")
    if lock.strip():
        uv_pip_install(venv, lock_file, env=net, timeout=600)
    site = site_packages(venv, env=clean_env(home))
    (site / "nanoagent_instance.pth").write_text("".join(f"{(repo_dir / entry).resolve()}\n" for entry in env.path_entries), encoding="utf-8")
    for runner in ("nanoagent_pytest_json.py", "nanoagent_django_runner.py"):
        shutil.copyfile(RUNNERS_DIR / runner, venv / runner)
    marker.write_text(json.dumps(wanted), encoding="utf-8")
    timings["env_build_s"] = round(time.perf_counter() - started, 1)
    return venv


def outcome_of(outcomes: dict[str, str], test: str) -> set[str]:
    return {value for key, value in outcomes.items() if key == test or key.startswith(test + "[")}


def cases_of(outcomes: dict[str, str], test: str) -> dict[str, str]:
    return {key: value for key, value in outcomes.items() if key == test or key.startswith(test + "[")}


def check(row: dict, meta: dict, worker: Path) -> dict:
    """V1-V3 and the gold for one instance."""
    instance = row["instance_id"]
    started = time.perf_counter()
    timings: dict = {}
    result = {"id": instance, "repo": row["repo"], "version": row["version"], "ok": False, "timings": timings}

    def fail(reason: str, detail: str) -> dict:
        timings["total_s"] = round(time.perf_counter() - started, 1)
        return {**result, "reason": reason, "detail": detail[:1500]}

    if row["repo"] in EXCLUDED_REPOS:
        return fail("c_extension", EXCLUDED_REPOS[row["repo"]])
    if instance in meta.get("mismatches", {}):
        return fail("dataset_mismatch", meta["mismatches"][instance])
    env_key = env_id(row["repo"], row["version"])
    try:
        env = catalog.env(env_key)
    except KeyError:
        report = read_json(BUILD / "envs.json", {}).get(env_key, {})
        return fail(report.get("reason", "no_recipe"), report.get("detail", f"no environment for {env_key}"))
    test_files = patch_files(row["test_patch"])
    fix_files = patch_files(row["patch"])
    test_dirs = test_dirs_of(row["repo"], test_files)
    result.update({"env": env_key, "test_dirs": test_dirs, "fix_files": fix_files, "upstream_test_files": test_files, "title": title_of(row["problem_statement"])})

    # V1: the archive and its digests.
    clock = time.perf_counter()
    try:
        data = tarball_bytes(row["repo"], row["base_commit"])
    except RuntimeError as error:
        return fail("too_large" if "larger" in str(error) else "error", str(error))
    timings["download_s"] = round(time.perf_counter() - clock, 1)
    repo_dir = worker / "repo"
    if repo_dir.exists():
        shutil.rmtree(repo_dir)
    extract(data, repo_dir)
    post_setup(repo_dir, env.post_setup)
    files, tracked_sha, protected_sha = digests(repo_dir, tuple(test_dirs))
    result.update({"archive_bytes": len(data), "tracked_files": len(files), "tracked_list_sha256": tracked_sha, "protected_tree_sha256": protected_sha})
    init_git(repo_dir)

    # V2: the environment.
    try:
        venv = ensure_env(env, worker, repo_dir, timings)
    except RuntimeError as error:
        return fail("env_unbuildable", str(error))
    where = Where(repo=repo_dir, venv=venv, runs=worker / "runs", home=worker / "home")
    what = What(framework=env.runner, env=env)
    check_env = clean_env(where.home, path_dirs=[venv / "bin"])
    imported = run([venv_python(venv), "-c", f"import {env.import_check}"], cwd=repo_dir, env=check_env, timeout=120)
    if imported.exit_code:
        return fail("env_unbuildable", f"import {env.import_check} fails: {imported.output[-800:]}")

    # Names, from the patched test modules.
    try:
        apply_patch(repo_dir, row["test_patch"].encode("utf-8"))
    except RuntimeError as error:
        return fail("error", f"the test patch does not apply: {error}")
    patched = {path: (repo_dir / path).read_text(encoding="utf-8", errors="replace") for path in test_files if path.endswith(".py") and (repo_dir / path).is_file()}
    f2p_names = json.loads(row["FAIL_TO_PASS"])
    mapped, unmapped = map_names(row["repo"], f2p_names, patched)
    p2p_mapped, _ = map_names(row["repo"], json.loads(row["PASS_TO_PASS"]), patched)
    result.update({"f2p": len(f2p_names), "f2p_unmapped": unmapped[:20]})
    if not mapped:
        return fail("names_unmapped", f"none of {len(f2p_names)} FAIL_TO_PASS names is a test in the patched files: {unmapped[:5]}")
    f2p = sorted(set(mapped.values()))
    modules = sorted({test.split("::", 1)[0] for test in f2p})

    def suite(label: str, targets: list[str], seed: int, reverse: bool) -> dict:
        found = run_suite(what, where, targets, timeout=RUN_CAP, tail=40, label=label, seed=seed, reverse=reverse)
        timings[f"{label}_s"] = found.seconds
        if found.timed_out:
            raise TimeoutError(f"{label} took more than {RUN_CAP:.0f} s")
        if not found.recorded:
            raise RuntimeError(f"{label} recorded no outcome: {found.output[-600:]}")
        return {"outcomes": found.outcomes, "crash": found.crash, "collection_errors": found.collection_errors}

    # V3: the upstream test fails on the buggy commit and passes with the fix, twice each.
    try:
        buggy_a = suite("buggy_a", modules, 0, False)
        buggy_b = suite("buggy_b", f2p, 1, True)
        apply_patch(repo_dir, row["patch"].encode("utf-8"))
        fixed_a = suite("fixed_a", modules, 0, False)
        fixed_b = suite("fixed_b", f2p, 1, True)
        apply_patch(repo_dir, row["patch"].encode("utf-8"), reverse=True)
    except TimeoutError as error:
        return fail("too_slow", str(error))
    except RuntimeError as error:
        return fail("error", str(error))
    collection = set(buggy_a["collection_errors"]) | set(buggy_b["collection_errors"])
    good, not_failing, not_passing, flaky = [], [], [], []
    for test in f2p:
        a, b = outcome_of(buggy_a["outcomes"], test), outcome_of(buggy_b["outcomes"], test)
        c, d = outcome_of(fixed_a["outcomes"], test), outcome_of(fixed_b["outcomes"], test)
        if a != b or c != d:
            flaky.append(test)
        elif not a or a - FAILING or any(test.split("::", 1)[0] in item for item in collection):
            not_failing.append(test)
        elif c != {"passed"}:
            not_passing.append(test)
        else:
            good.append(test)
    p2p_in_modules = sorted({test for test in p2p_mapped.values() if test.split("::", 1)[0] in modules})
    p2p_broken = sorted(test for test in p2p_in_modules if outcome_of(buggy_a["outcomes"], test) != outcome_of(fixed_a["outcomes"], test))
    result.update({"f2p_ids": f2p, "good_f2p": good, "not_failing": not_failing, "not_passing": not_passing, "flaky": flaky, "p2p_in_modules": len(p2p_in_modules), "p2p_changed": p2p_broken[:20]})
    module_seconds = {"buggy": timings.get("buggy_a_s"), "fixed": timings.get("fixed_a_s")}
    result["module_seconds"] = module_seconds
    if not good:
        reason = "flaky" if flaky else "f2p_not_failing" if not_failing else "f2p_not_passing"
        return fail(reason, f"good {len(good)}, not failing {not_failing[:3]}, not passing {not_passing[:3]}, flaky {flaky[:3]}")

    # The gold: from the base modules (the test patch reverted) and the patched ones.
    apply_patch(repo_dir, row["test_patch"].encode("utf-8"), reverse=True)
    if git_status(repo_dir):
        return fail("error", f"the checkout is not clean after the oracle's runs: {git_status(repo_dir)[:5]}")
    base_files = {path: (pristine_bytes(repo_dir, path) or b"").decode("utf-8", errors="replace") if pristine_bytes(repo_dir, path) is not None else None for path in patched}

    def importable(statement: str) -> bool:
        probe = run([venv_python(venv), "-c", statement], cwd=repo_dir, env=check_env, timeout=60)
        return probe.exit_code == 0

    try:
        made = gold_module.build(base_files, patched, good, importable)
    except gold_module.GoldError as error:
        return fail("gold_failed", str(error))
    target = repo_dir / made.path
    target.parent.mkdir(parents=True, exist_ok=True)
    if made.mode == "append":
        target.write_bytes(target.read_bytes() + made.content.encode("utf-8"))
    else:
        target.write_text(made.content, encoding="utf-8")
    try:
        whole = suite("gold_buggy_file", [made.path], 0, False)
        gold_buggy = suite("gold_buggy", made.tests, 1, True)
        apply_patch(repo_dir, row["patch"].encode("utf-8"))
        gold_fixed = suite("gold_fixed", made.tests, 0, False)
        apply_patch(repo_dir, row["patch"].encode("utf-8"), reverse=True)
    except TimeoutError as error:
        return fail("too_slow", str(error))
    except RuntimeError as error:
        return fail("gold_failed", str(error))
    problems = []
    if whole["collection_errors"]:
        problems.append(f"the module does not collect with the gold: {whole['collection_errors'][:2]}")
    for test in made.tests:
        # As the verifier judges a function: the same non-empty set of cases fails in both buggy runs (the
        # rest pass, as controls), and every case passes with the fix.
        first_run, second_run = cases_of(whole["outcomes"], test), cases_of(gold_buggy["outcomes"], test)
        failing_first = {key for key, value in first_run.items() if value in FAILING}
        if (
            not failing_first
            or failing_first != {key for key, value in second_run.items() if value in FAILING}
            or (set(first_run.values()) | set(second_run.values())) - FAILING - {"passed"}
        ):
            problems.append(f"{test} does not fail on the buggy commit")
        if outcome_of(gold_fixed["outcomes"], test) != {"passed"} or set(cases_of(gold_fixed["outcomes"], test)) != set(first_run):
            problems.append(f"{test} does not pass with the fix")
    existing = sorted(collect_test_ids(made.path, base_files.get(made.path) or ""))
    broken = [test for test in existing if outcome_of(whole["outcomes"], base_id(test)) & {"error"} and not outcome_of(buggy_a["outcomes"], base_id(test)) & {"error"}]
    if broken:
        problems.append(f"existing tests error with the gold: {broken[:3]}")
    if made.mode == "append":
        git(repo_dir, "checkout", "HEAD", "--", made.path)
    else:
        target.unlink(missing_ok=True)
    if problems:
        return fail("gold_failed", "; ".join(problems))
    result.update({
        "ok": True,
        "gold": {"path": made.path, "mode": made.mode, "content": made.content, "tests": made.tests, "added_lines": made.added_lines},
        "issue_sha256": meta["rows"][instance]["issue_sha256"],
        "fix_sha256": meta["rows"][instance]["fix_sha256"],
        "test_patch_sha256": meta["rows"][instance]["test_patch_sha256"],
        "row": meta["rows"][instance]["row"],
    })  # fmt: skip
    timings["total_s"] = round(time.perf_counter() - started, 1)
    return result


def worker_check(row: dict, meta: dict) -> dict:
    worker = BUILD / "work" / f"w{os.getpid()}"
    worker.mkdir(parents=True, exist_ok=True)
    pythons.CACHE_DIR = BUILD / "pythons"
    try:
        return check(row, meta, worker)
    except Exception as error:  # noqa: BLE001 - one instance's failure never stops the others
        return {"id": row["instance_id"], "repo": row["repo"], "version": row["version"], "ok": False, "reason": "error", "detail": f"{type(error).__name__}: {error}\n{traceback.format_exc()[-1200:]}", "timings": {}}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("only", nargs="*")
    parser.add_argument("--jobs", type=int, default=6)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    meta = read_json(BUILD / "dataset.json")
    if not meta:
        sys.exit("run plugin.tools_dev.dataset first")
    rows = [row for row in load_dataset() if not args.only or row["instance_id"] in args.only or row["repo"] in args.only]
    out = BUILD / "oracle"
    out.mkdir(parents=True, exist_ok=True)
    todo = [row for row in rows if args.force or not (out / f"{row['instance_id']}.json").is_file()]
    todo.sort(key=lambda row: (row["repo"], row["version"]))  # a worker meets one environment after another
    log(f"{len(todo)} of {len(rows)} instances to check, {args.jobs} workers")
    done = 0
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(worker_check, row, meta): row["instance_id"] for row in todo}
        for future in as_completed(futures):
            found = future.result()
            write_json(out / f"{found['id']}.json", found)
            done += 1
            log(f"{done}/{len(todo)} {'OK  ' if found['ok'] else 'FAIL'} {found['id']} {found.get('reason', '')} {found.get('timings', {}).get('total_s', '')}s {('' if found['ok'] else found.get('detail', ''))[:160]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
