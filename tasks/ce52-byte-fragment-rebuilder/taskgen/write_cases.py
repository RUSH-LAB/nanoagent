"""Writes ce52-byte-fragment-rebuilder's five use-case JSON files. Run from the worktree."""

import json
from pathlib import Path

TASK = Path.cwd() / "tasks/ce52-byte-fragment-rebuilder"
CASES = {
    "001": (
        "orders_2025.csv",
        "My download of orders_2025.csv from the shop's export page kept dropping, and the downloader left its parts folder "
        "and state file behind. Can you stitch the parts back into orders_2025.csv and tell me if anything is missing?",
    ),
    "002": (
        "sensor_log_march.csv",
        "The March sensor export got interrupted, everything the downloader saved is in this folder. Is the file all there? "
        "If not, which bytes do I still need to fetch?",
    ),
    "003": (
        "inventory_export.csv",
        "Halfway through downloading inventory_export.csv from the ERP the connection dropped, and I resumed it a while "
        "later. Can you put it together from the parts and tell me whether it's usable?",
    ),
    "004": (
        "survey_responses.csv",
        "I downloaded survey_responses.csv and the middle part looked off, so I fetched that range again, twice. All the "
        "parts are in survey_responses.csv.parts. Can you rebuild the file from what I have?",
    ),
    "005": (
        "access_2025-11-30.log",
        "can you rebuild yesterday's access log from these download parts? the downloader said it finished but never "
        "assembled the file",
    ),
}

for case, (name, prompt) in CASES.items():
    folder = TASK / "use-cases/files" / case
    files = {f"{name}.download.json": f"use-cases/files/{case}/{name}.download.json"}
    for part in sorted((folder / f"{name}.parts").iterdir()):
        files[f"{name}.parts/{part.name}"] = f"use-cases/files/{case}/{name}.parts/{part.name}"
    data = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
