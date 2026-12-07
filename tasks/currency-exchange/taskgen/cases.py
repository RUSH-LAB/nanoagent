"""Write currency-exchange's five use cases (gen.py writes the files and verifiers). Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/currency-exchange"
XML = "eurofxref-hist-90d.xml"
CASES = {
    "001": (XML, "The hotel in Zurich charged me 1,284.50 Swiss francs on Saturday 12 September. Expenses wants it in euros at the ECB reference rate, and I've downloaded their rates file. How much do I claim?"),
    "002": ("eurofxref-hist.csv", "A US client paid us 18,750 USD on 26 December 2024. For the books I need it in GBP at the ECB reference rate. The ECB history file is attached."),
    "003": (XML, "I need to put a payment of 85,000 roubles from 2 October into euros using the ECB reference rates, their 90-day file is attached. What's the figure?"),
    "004": (XML, "what's 2,480,000 yen in US dollars at the ECB rates for 14 October? rates file attached"),
    "005": ("eurofxref-hist.csv", "Our Swedish supplier's invoice is 9,800 SEK, dated 1 May 2025, and our Danish company books it in DKK at the ECB reference rate. eurofxref-hist.csv is attached. What amount do we book?"),
}
for case, (name, prompt) in CASES.items():
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
