"""Writes customs-manifest-audit's five use-case JSON files. Run from the worktree."""

import json
from pathlib import Path

TASK = Path.cwd() / "tasks/customs-manifest-audit"
PROMPTS = {
    "001": "The forwarder just sent the manifest for our next container. Can you check it against the tariff schedule and the "
    "current trade measures notice before I file the entry? I need every problem on it and the duty we'll actually owe.",
    "002": "audit this manifest please, flag anything wrong and tell me the duty. schedule and the measures notice are in the folder",
    "003": "Hi, I'm covering for Dana this week and have to sign off on this shipment. The manifest, the tariff schedule and the "
    "trade measures notice are attached. Which lines have problems, and what duty is due?",
    "004": "Small mixed shipment this time, so I'm hoping it falls under de minimis. Can you audit the manifest against the "
    "schedule and the notice and tell me what's wrong with it and what duty we owe?",
    "005": "Before we clear this one, can you go through the manifest line by line against the tariff schedule and the trade "
    "measures notice? List the issues and the duty payable.",
}

for case, prompt in PROMPTS.items():
    files = {name: f"use-cases/files/{case}/{name}" for name in ("manifest.csv", "tariff_schedule.csv", "trade_measures.txt")}
    data = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
