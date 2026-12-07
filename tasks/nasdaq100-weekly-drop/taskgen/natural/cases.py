"""Write use-cases/NNN.json: each prompt as the person would type it, and the files they have. The data is a past
snapshot, so each prompt names its moment with the year; none says what today is."""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1])  # tasks/nasdaq100-weekly-drop
PROMPTS = {
    "001": "Here's the Nasdaq-100 data for the week ending Friday, October 16, 2026. Which stocks dropped 5% or more that week, "
           "and by how much?",
    "002": "Which Nasdaq-100 names were down at least 5% on the week as of 2 pm New York time on Friday, November 27, 2026, and "
           "how much was each down? The data is in the folder.",
    "003": "As of 10 am Eastern on Thursday, December 3, 2026, which Nasdaq-100 stocks had fallen 5% or more over the past week? "
           "Please list each one with its change. The snapshot is attached.",
    "004": "Which Nasdaq-100 stocks had lost 5% or more over the past week as of Tuesday, January 20, 2026, before the market "
           "opened, and how much did each lose? Everything is in the folder.",
    "005": "as of monday july 6 2026 before the bell, which nasdaq-100 stocks were down 5% or more on the week, and by how much?",
}
for case, prompt in PROMPTS.items():
    folder = TASK / "use-cases/files" / case
    files = {path.name: f"use-cases/files/{case}/{path.name}" for path in sorted(folder.iterdir())}
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(body, indent=2) + "\n")
    print(case, sorted(files))
