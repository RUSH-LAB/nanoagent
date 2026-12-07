"""Write cash-flow-bridge-auditor's five use cases (gen.py writes the statements and verifiers). Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/cash-flow-bridge-auditor"
CASES = {
    "001": ("aurora_media_cash_flow_2024.csv", "My analyst sent over the draft cash bridge for the Aurora Media board pack: opening cash 100, operating 45, investing -20, financing 12, FX -5 and closing 135, all in USD millions. The audited cash flow statement is attached. Can you check the bridge against it before it goes out?"),
    "002": ("Beacon Labs FY24 cash flow statement.csv", "Can you audit this bridge for Beacon Labs against the FY24 statement I've attached? Opening 0, operating -10, investing -25, financing 55, FX 0, closing 20, in USD m. The numbers tie out, so it should be quick."),
    "003": ("cedar_cfs_fy2024.csv", "Forwarding from Priya: \"Cedar Shipping FY2024 bridge, USD m: opening cash 200.0, operating cash flow 30, investing -40, financing -10, FX effect 5.0, closing cash 185.\" The statement is cedar_cfs_fy2024.csv. Anything wrong with it?"),
    "004": ("delta_arts_statement_of_cash_flows.csv", "delta arts bridge check: 50 opening, 0 operating, 0 investing, 0 financing, 1.25 fx, 50 closing, in millions. statement attached"),
    "005": ("aurora_media_cash_flow_2024.csv", "Quick one: does the Aurora Media FY2024 cash bridge match the audited statement? The draft has opening 100, operating 50, investing -20, financing 10, FX -5 and closing 140, USD m. The statement is aurora_media_cash_flow_2024.csv."),
}
for case, (name, prompt) in CASES.items():
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
