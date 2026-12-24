"""Step 4b: where each instance's texts come from at run time, proven before they are relied on.

    uv run --frozen python -m plugin.tools_dev.sources [ids...]

- Bug reports ship with the plugin (``data/issues.json``, written by make_catalog): this reads every
  SWE-bench Verified row from the Hugging Face datasets server again (5 pages of 100) and records the
  sha256 of each row's problem statement, which make_catalog requires to equal the published copy's.
- The fix is fetched when judging, from the dataset server, else from the pull request's diff on
  GitHub: this fetches each oracle-validated instance's ``github.com/<repo>/pull/<n>.diff`` (one at a
  time, a second apart; cached under build/pulls/) and records whether plugin.upstream.pull_fix gives
  the dataset's fix byte for byte. Only those instances get ``fix_fallback``.

Writes build/sources.json."""

from __future__ import annotations

import argparse
import sys
import time

from plugin import upstream
from plugin.tools_dev.shared import BUILD, load_dataset, log, read_json, sha256_text, write_json

PULLS = BUILD / "pulls"
PAUSE_S = 1.0


def pull_diff(repo: str, number: int) -> str:
    cached = PULLS / f"{repo.replace('/', '__')}-{number}.diff"
    if cached.is_file():
        return cached.read_text(encoding="utf-8")
    url = upstream.PULL_DIFF_URL.format(repo=repo, number=number)
    body = upstream.get(url, what="the pull request's diff", timeout=60.0, max_bytes=16 << 20, accept="text/plain").body
    text = body.decode("utf-8")
    PULLS.mkdir(parents=True, exist_ok=True)
    cached.write_text(text, encoding="utf-8")
    time.sleep(PAUSE_S)
    return text


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("only", nargs="*")
    args = parser.parse_args(argv)
    found = read_json(BUILD / "sources.json", {"issues": {}, "pulls": {}})
    local = load_dataset()
    if not args.only:
        issues: dict[str, str] = {}
        revision = ""
        for offset in range(0, len(local), upstream.PAGE):
            page, revision = upstream.rows(offset, upstream.PAGE)
            for item in page:
                issues[item["row"]["instance_id"]] = sha256_text(item["row"].get("problem_statement", ""))
            log(f"rows {offset}-{offset + len(page) - 1}: {len(issues)} problem statements")
        found["issues"], found["revision"], found["read_at"] = issues, revision, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for row in local:
        instance = row["instance_id"]
        oracle = read_json(BUILD / "oracle" / f"{instance}.json")
        if not oracle or not oracle.get("ok") or (args.only and instance not in args.only):
            continue
        number = int(instance.rsplit("-", 1)[1])
        try:
            fix = upstream.pull_fix(pull_diff(row["repo"], number), oracle["fix_files"])
            equal = fix == row["patch"]
            detail = "byte-equal" if equal else f"differs ({len(fix)} vs {len(row['patch'])} bytes)"
        except (RuntimeError, UnicodeDecodeError) as error:
            equal, detail = False, str(error)
        found["pulls"][instance] = {"equal": equal, "detail": detail, "sha256": oracle["fix_sha256"]}
        log(f"{instance}: {detail}")
    write_json(BUILD / "sources.json", found)
    pulls = found["pulls"]
    log(f"{sum(1 for item in pulls.values() if item['equal'])} of {len(pulls)} pull request diffs give the dataset's fix")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
