"""The formalization of every task in every handbook mode, as the installed nanoagent sends it. No model is called.

    uv run reports/tss10/make_formal.py

Writes formal/<task>.json, the definition nanoagent-bloom sends, and formal/index.json: for each task its
task_code_hash and, per mode, how the handbook was sent, its words, markers and the SHA-256 of the text sent. The
comparison scripts read the index to tell which runs of an older harness version sent the very text the
installed version sends, and so still count (see equivalent() in make_comparison.py).
"""

import hashlib
import importlib.metadata
import json
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict
from pathlib import Path

from nanoagent.cli.bench import formalize
from nanoagent.handbook.compress import MODES

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "benchmark"))
import plugins  # noqa: E402

TASKS = ["alaska-aam60-flight-policy", "ipa-flight-policy", "blackbaud-flight-policy", "tamucc-flight-policy", "nebraska-flight-policy",
         "energy-corporate-flight-booking", "shipping-company-flight-booking", "pharma-distributor-flight-booking-v1",
         "telecommunications-flight-booking-v1", "marketing-flight-booking"]
SYSTEM_PROMPT = "You are a helpful assistant."


def commit() -> str:
    """The nanoagent commit installed, from its direct_url.json."""
    url = json.loads(importlib.metadata.distribution("nanoagent").read_text("direct_url.json") or "{}")
    return url.get("vcs_info", {}).get("commit_id", "unknown")


def main() -> None:
    out = HERE / "formal"
    out.mkdir(exist_ok=True)
    index = {"benchmark_version": plugins.benchmark_version(), "nanoagent_commit": commit(), "tasks": {}}
    hashes = plugins.task_code_hashes()
    for task in TASKS:
        entry = {"task_code_hash": hashes[task], "handbook": {}}
        with tempfile.TemporaryDirectory() as tmp:
            skills = Path(tmp) / "skills"
            shutil.copytree(ROOT / "tasks" / task / "skill", skills)
            for mode in MODES:
                started = time.perf_counter()
                definition, _ = formalize(skills, SYSTEM_PROMPT, mode)
                made = definition.handbook
                record = {name: value for name, value in asdict(made).items() if name not in ("text", "mode", "units", "kept_units")}
                record |= {"sha256": hashlib.sha256(made.text.encode("utf-8")).hexdigest(), "system_prompt_chars": len(definition.system_prompt),
                           "milliseconds": round(1000 * (time.perf_counter() - started), 3)}
                entry["handbook"][mode] = dict(sorted(record.items()))
                if mode == "bloom":
                    (out / f"{task}.json").write_text(json.dumps({"skill": definition.skill, "description": definition.description, "tools": list(definition.tools),
                                                                  "max_steps": 30, "handbook": {"file": "policy.txt", **{k: v for k, v in asdict(made).items() if k != "text"}, "sha256": record["sha256"]},
                                                                  "system_prompt": definition.system_prompt.replace(str(skills), "<skills>")}, indent=2) + "\n", encoding="utf-8")
        index["tasks"][task] = entry
    (out / "index.json").write_text(json.dumps(index, indent=1) + "\n", encoding="utf-8")
    for task, entry in index["tasks"].items():
        print(task, {mode: (h["sent"], h["words_sent"]) for mode, h in entry["handbook"].items()})


if __name__ == "__main__":
    main()
