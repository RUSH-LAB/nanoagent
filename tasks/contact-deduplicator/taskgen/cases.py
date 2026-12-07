"""Write contact-deduplicator's five use cases (gen.py writes the exports and verifiers). Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/contact-deduplicator"
CASES = {
    "001": ("contacts.vcf", "I exported my phone's contacts to contacts.vcf. I'm pretty sure some people are in there two or three times. Which ones are duplicates?"),
    "002": ("outlook_contacts.csv", "Before we move to the new CRM I need to know which entries in our Outlook export are the same person. File's outlook_contacts.csv."),
    "003": ("google-contacts.csv", "can you find the duplicates in my google contacts export? google-contacts.csv"),
    "004": ("Contacts.vcf", "My mum keeps saying her address book has doubles in it. I've got her Contacts.vcf here, can you check whether any of the entries are actually duplicates?"),
    "005": ("export.vcf", "Cleaning up my contacts before I switch phones. The export is export.vcf. Can you tell me which contacts are duplicates of each other so I can merge them?"),
}
for case, (name, prompt) in CASES.items():
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
