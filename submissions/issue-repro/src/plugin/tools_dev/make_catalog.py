"""Steps 5 and 7: src/plugin/data/catalog.json from the oracle's and the harness's results.

    uv run --frozen python -m plugin.tools_dev.make_catalog --provisional   # offer every instance the oracle passed
    uv run --frozen python -m plugin.tools_dev.make_catalog                 # offer those whose gold also passed
                                                                             # the harness (V4-V6), with fit tags

The fit tag comes from the timing pass (build/harness/fit.json: one case at a time, under
seatbelt, from a cold cache): "hosted" when the answer key, set-up, a test run and judging take
at most 60 s of tool time, set-up at most 45 s and judging at most 40 s, each in one call;
"local" otherwise. An instance whose test modules took more than three quarters of the judge's
whole-file run cap in the oracle is rejected as too slow, as is one whose gold timed out in the
harness. Every other SWE-bench Verified instance is listed under "rejected" with the plain
reason, which the plugin and the verifier both show."""

from __future__ import annotations

import argparse
import sys
import time

from plugin import catalog
from plugin.judge import FILE_RUN_CAP
from plugin.tools_dev.shared import (
    BUILD,
    DATA,
    FIT_FILE,
    REASONS,
    ROOT,
    load_dataset,
    log,
    read_json,
    sha256_text,
    write_json,
)

LICENSES = {
    "django/django": "BSD-3-Clause", "sympy/sympy": "BSD-3-Clause", "sphinx-doc/sphinx": "BSD-2-Clause", "pytest-dev/pytest": "MIT",
    "pallets/flask": "BSD-3-Clause", "psf/requests": "Apache-2.0", "pylint-dev/pylint": "GPL-2.0", "pydata/xarray": "Apache-2.0",
    "mwaskom/seaborn": "BSD-3-Clause",
}  # fmt: skip
LIMITS = {"max_new_tests": 5, "max_added_lines": 150, "max_changed_files": 2}
HOSTED = {"tool_s": 60.0, "setup_s": 45.0, "judge_s": 40.0}
SLOW_MODULE_S = 0.75 * FILE_RUN_CAP  # the judge runs whole test files (baseline, buggy_1) under FILE_RUN_CAP


def module_seconds(found: dict) -> float:
    """The oracle's slowest run of whole test modules: the upstream ones, buggy and fixed, and the gold's."""
    timings = found.get("timings", {})
    return max(timings.get(key) or 0.0 for key in ("buggy_a_s", "fixed_a_s", "gold_buggy_file_s"))


def counted_lines(content: str) -> int:
    """The gold's added lines as the judge and the verifier count them (git's numstat of the change):
    every line of the appended or created text, blank ones included."""
    return content.count("\n") + (0 if content.endswith("\n") or not content else 1)


def timed_out(verdict: dict) -> bool:
    return "(timed out)" in str(verdict.get("message") or "")


def fit_of(timing: dict | None) -> tuple[str, str]:
    if not timing:
        return "local", "Not measured on a hosted run yet: treat it as local runner only."
    tool = timing["tool_s"]
    over = [
        *([f"{tool:.0f} s of tool time in all (a hosted run allows about {HOSTED['tool_s']:.0f} s)"] if tool > HOSTED["tool_s"] else []),
        *([f"set-up took {timing['setup_s']:.0f} s (about {HOSTED['setup_s']:.0f} s fit)"] if timing["setup_s"] > HOSTED["setup_s"] else []),
        *([f"judging took {timing['judge_s']:.0f} s (about {HOSTED['judge_s']:.0f} s fit)"] if timing["judge_s"] > HOSTED["judge_s"] else []),
        *(["set-up or judging needed more than one call"] if not timing["single_calls"] else []),
    ]
    if not over:
        return "hosted", f"Fits a hosted run: about {tool:.0f} s of tool time measured (set-up {timing['setup_s']:.0f} s, judging {timing['judge_s']:.0f} s)."
    return "local", (
        f"Local runner only: {'; '.join(over)}, which leaves too little of a hosted run's 180 s for the model. "
        "Run it with a longer per-call timeout, for example nanoagent plugin agent ... timeout=600."
    )


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--provisional", action="store_true")
    args = parser.parse_args(argv)
    meta = read_json(BUILD / "dataset.json")
    envs = catalog.read("envs.json")["envs"]
    gold_pass = read_json(BUILD / "harness" / "gold.json", {})
    timing = read_json(FIT_FILE, {})
    sources = read_json(BUILD / "sources.json")
    if not sources or not sources.get("issues"):
        sys.exit("run plugin.tools_dev.sources first")
    offered, rejected, issues = {}, {}, {}
    for row in load_dataset():
        instance = row["instance_id"]
        found = read_json(BUILD / "oracle" / f"{instance}.json")
        if found is None:
            rejected[instance] = {"reason": "error", "detail": "the build has not checked it"}
            continue
        if not found["ok"]:
            reason = found.get("reason", "error")
            rejected[instance] = {"reason": reason, "detail": REASONS.get(reason, REASONS["error"])}
            continue
        # The bundled bug report: the published copy, equal by sha256 to the Hugging Face row read for this build.
        issue = row["problem_statement"]
        if not (sha256_text(issue) == found["issue_sha256"] == sources["issues"].get(instance)):
            rejected[instance] = {"reason": "dataset_mismatch", "detail": REASONS["dataset_mismatch"]}
            continue
        if module_seconds(found) > SLOW_MODULE_S:
            rejected[instance] = {"reason": "too_slow", "detail": REASONS["too_slow"]}
            continue
        if not args.provisional:
            verdict = gold_pass.get(instance)
            if not verdict or not verdict.get("valid"):
                reason = "too_slow" if verdict and timed_out(verdict) else "gold_failed"
                rejected[instance] = {"reason": reason, "detail": REASONS[reason]}
                continue
        fit, note = fit_of(timing.get(instance))
        number = instance.rsplit("-", 1)[1]
        offered[instance] = {
            "row": found["row"],
            "repo": row["repo"],
            "version": row["version"],
            "base_commit": row["base_commit"],
            "created_at": row["created_at"],
            "title": found["title"],
            "difficulty": row.get("difficulty", ""),
            "license": LICENSES.get(row["repo"], ""),
            "pull_request": f"https://github.com/{row['repo']}/pull/{number}",
            "issue_sha256": found["issue_sha256"],
            "fix_sha256": found["fix_sha256"],
            "fix_fallback": bool(sources["pulls"].get(instance, {}).get("equal")),
            "test_patch_sha256": found["test_patch_sha256"],
            "fix_files": found["fix_files"],
            "env": found["env"],
            "test_dirs": found["test_dirs"],
            "test_globs": envs[found["env"]].get("test_globs", []),
            "upstream_test_files": found["upstream_test_files"],
            "tracked_files": found["tracked_files"],
            "tracked_list_sha256": found["tracked_list_sha256"],
            "protected_tree_sha256": found["protected_tree_sha256"],
            "archive_bytes": found["archive_bytes"],
            "limits": LIMITS,
            "gold": {"path": found["gold"]["path"], "tests": len(found["gold"]["tests"]), "added_lines": counted_lines(found["gold"]["content"]), "mode": found["gold"]["mode"]},
            "timings": {**found.get("timings", {}), **({"measured": timing[instance]} if instance in timing else {})},
            "fit": fit,
            "fit_note": note,
            "validated": {"native": ["macos-arm64"], "resolved": ["macos-x86_64", "linux-x86_64"], "harness": bool(gold_pass.get(instance, {}).get("valid"))},
        }
        issues[instance] = issue
    data = {
        "version": 2,
        "dataset": {"hf_id": "princeton-nlp/SWE-bench_Verified", "revision": meta["revision"], "license": "MIT", "rows": len(load_dataset()), "url": "https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified"},
        "built": {"plugin": "0.2.0", "uv": "0.12.22", "at": time.strftime("%Y-%m-%d"), "platform": "macos-arm64", "provisional": bool(args.provisional)},
        "offered": offered,
        "rejected": rejected,
    }
    write_json(DATA / "catalog.json", data)
    write_json(DATA / "issues.json", {"dataset": data["dataset"]["hf_id"], "revision": sources.get("revision", ""), "read_at": sources.get("read_at", ""), "issues": issues})
    counts: dict[str, int] = {}
    for item in rejected.values():
        counts[item["reason"]] = counts.get(item["reason"], 0) + 1
    hosted = sum(1 for item in offered.values() if item["fit"] == "hosted")
    fallback = sum(1 for item in offered.values() if item["fix_fallback"])
    log(f"offered {len(offered)} ({hosted} hosted, {fallback} with the pull request fallback), rejected {len(rejected)}: {dict(sorted(counts.items()))}")
    if not args.provisional:
        write_readme_numbers(offered, rejected)
    return 0


def write_readme_numbers(offered: dict, rejected: dict) -> None:
    """The catalog's numbers in the README, between its markers."""
    repos: dict[str, list[int]] = {}
    for item in offered.values():
        counts = repos.setdefault(item["repo"], [0, 0])
        counts[0] += 1
        counts[1] += item["fit"] == "hosted"
    reasons: dict[str, int] = {}
    for item in rejected.values():
        reasons[item["reason"]] = reasons.get(item["reason"], 0) + 1
    hosted = sum(counts[1] for counts in repos.values())
    fallback = sum(1 for item in offered.values() if item["fix_fallback"])
    lines = [
        (
            f"This build offers **{len(offered)} of the dataset's {len(offered) + len(rejected)} instances**, "
            f"{hosted} of them tagged `hosted` and {len(offered) - hosted} `local`; for {fallback} of them the judge can "
            "also take the fix from the pull request's diff:"
        ),
        "",
        "| Repository | Offered | Hosted |",
        "|---|---|---|",
        *(f"| {repo} | {counts[0]} | {counts[1]} |" for repo, counts in sorted(repos.items(), key=lambda item: -item[1][0])),
        "",
        "Not offered, by reason: " + ", ".join(f"{REASONS.get(reason, reason)} ({count})" for reason, count in sorted(reasons.items(), key=lambda item: -item[1])) + ".",
    ]
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    start, end = "<!-- catalog-numbers -->\n", "<!-- /catalog-numbers -->"
    if start in text and end in text:
        head, rest = text.split(start, 1)
        _, tail = rest.split(end, 1)
        readme.write_text(head + start + "\n".join(lines) + "\n" + end + tail, encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
