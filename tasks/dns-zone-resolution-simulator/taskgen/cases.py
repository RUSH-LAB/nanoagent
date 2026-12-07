"""Write dns-zone-resolution-simulator's five use cases (gen.py writes the zones and verifiers). Run: python cases.py <repo>"""

import json
import sys
from pathlib import Path

TASK = Path(sys.argv[1]) / "tasks/dns-zone-resolution-simulator"
CASES = {
    "001": ("db.example.org", "Sanity check before I reload bind with the new db.example.org. What will an A lookup for cdn.example.org return, and AAAA for www.example.org, A for shop.example.org and A for www.example.org?"),
    "002": ("corp.example.net.zone", "Going only by corp.example.net.zone, what do these return, in this order: A webmail.corp.example.net, A intranet.corp.example.net, AAAA webmail.corp.example.net, AAAA vpn.corp.example.net and A old.corp.example.net? Someone says intranet is broken."),
    "003": ("v6.example.zone", "Our monitoring lists the addresses for www.v6.example in some odd order and I want the real answer the server gives. The zone is v6.example.zone. Resolve www.v6.example for AAAA, then for A, then AAAA for api.v6.example."),
    "004": ("shop.example.com.db", "Users say store.shop.example.com won't resolve but pay.shop.example.com works fine. Here's the zone file. Can you walk A lookups for store.shop.example.com and then pay.shop.example.com through it, and an AAAA lookup for edge.shop.example.com?"),
    "005": ("lab.example.zone", "lab.example.zone is our lab zone. What do A db.lab.example, AAAA db1.eu.lab.example, A printer.lab.example, AAAA nas.lab.example and A gw.eu.lab.example return?"),
}
for case, (name, prompt) in CASES.items():
    spec = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {name: f"use-cases/files/{case}/{name}"}}
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
