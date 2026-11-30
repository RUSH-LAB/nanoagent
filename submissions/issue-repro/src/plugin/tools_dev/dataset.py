"""Step 1: the dataset as the plugin will read it at run time. Fetches every SWE-bench Verified row
from the Hugging Face datasets server (5 pages of 100), checks each against the published copy
(same instance at the same offset, same bug report, fix and test patch, byte for byte) and writes
build/dataset.json: offsets, digests, the server's revision, and any row that differs."""

from __future__ import annotations

import sys

from plugin import upstream
from plugin.tools_dev.shared import BUILD, load_dataset, log, sha256_text, write_json


def main() -> int:
    local = load_dataset()
    rows: dict[str, dict] = {}
    mismatches: dict[str, str] = {}
    revision = ""
    for offset in range(0, len(local), upstream.PAGE):
        page, revision = upstream.rows(offset, upstream.PAGE)
        log(f"rows {offset}-{offset + len(page) - 1}, revision {revision[:12]}")
        for item in page:
            index, served = item["row_idx"], item["row"]
            published = local[index]
            instance = published["instance_id"]
            fields = ("instance_id", "patch", "test_patch", "problem_statement", "base_commit", "FAIL_TO_PASS", "PASS_TO_PASS")
            differing = [field for field in fields if served.get(field) != published.get(field)]
            if differing:
                mismatches[instance] = ", ".join(differing)
            rows[instance] = {
                "row": index,
                "repo": published["repo"],
                "version": published["version"],
                "base_commit": published["base_commit"],
                "environment_setup_commit": published["environment_setup_commit"],
                "created_at": published["created_at"],
                "difficulty": published.get("difficulty", ""),
                "issue_sha256": sha256_text(published["problem_statement"]),
                "fix_sha256": sha256_text(published["patch"]),
                "test_patch_sha256": sha256_text(published["test_patch"]),
            }
    write_json(BUILD / "dataset.json", {"revision": revision, "rows": rows, "mismatches": mismatches})
    log(f"{len(rows)} rows, {len(mismatches)} differ from the published copy")
    return 0 if len(rows) == len(local) else 1


if __name__ == "__main__":
    sys.exit(main())
