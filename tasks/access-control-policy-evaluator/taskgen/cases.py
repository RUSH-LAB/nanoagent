"""Write the five use cases and verifiers of access-control-policy-evaluator. Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/access-control-policy-evaluator"
PROMPTS = {
    "001": "Can you go through the permissions on the studio's shared drive? I exported them, the file's attached. I want to see exactly who can view and edit what, and which groups everyone ends up in.",
    "002": "I've attached the export of our infra access policy. Before Thursday's audit I need the full effective access matrix, every user against every resource and action, plus everyone's group memberships.",
    "003": "legal asked me to confirm who can actually get into their folders on the drive and who can't. the permissions export is attached, can you work it out",
    "004": "I'm trying to figure out why Kim can't approve Q4 in the ledger even though we gave her a direct rule for it. The access policy export is attached. Can you evaluate the whole thing so I can see where it's coming from?",
    "005": None,  # its prompt and verifier are written by hand: the message gives the policy
}
for case, prompt in PROMPTS.items():
    if prompt is None:
        continue
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {"policy.json": f"use-cases/files/{case}/policy.json"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of access-control-policy-evaluator: memberships.csv and decisions.csv computed from its policy.json."""

from acl import check_files, expected

EXPECTED = expected("{case}")


def check(run):
    return check_files(run, EXPECTED)
''',
        encoding="utf-8",
    )
