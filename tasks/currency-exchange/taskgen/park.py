"""Record currency-exchange as 'live service, pending' in submissions/invalid.json. Run: python park.py <repo>"""

import json
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "submissions/invalid.json"
data = json.loads(path.read_text(encoding="utf-8"))
data["currency-exchange"] = {
    "valid": False,
    "category": "live service, pending",
    "reason": "the answer is a conversion at the ECB euro reference rates of a past date, from a public live service whose answer for a case is fixed; the submission reads a saved snapshot of the ECB's history (verifier/data.py, built from eurofxref-hist.csv), a saved copy of the service's records",
}
path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
