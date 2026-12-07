"""Saves, once, the holidays Nager.Date (date.nager.at) gives for each case's country and years, in the submission's
Holiday shape, as tasks/holiday-deadline/verifiers/holidays.json: the facts the verifiers compute EXPECTED from. The
agent queries the live service itself.

    python3 save_facts.py <repo root>
"""

import json
import sys
import urllib.request
from pathlib import Path

URL = "https://date.nager.at/api/v3/PublicHolidays/{year}/{country}"
# Each case's country, for the start's year and the next (the submission's answer key pins both).
WANTED = [("US", 2024), ("US", 2025), ("DE", 2025), ("DE", 2026), ("GB", 2024), ("GB", 2025), ("CH", 2024), ("CH", 2025),
          ("US", 2026), ("US", 2027)]

facts = {}
for country, year in WANTED:
    request = urllib.request.Request(URL.format(year=year, country=country), headers={"User-Agent": "holiday-facts"})
    with urllib.request.urlopen(request, timeout=20) as response:
        items = json.loads(response.read().decode())
    facts[f"{country} {year}"] = [
        {"date": item["date"], "name": item["name"], "nationwide": bool(item["global"]),
         "regions": sorted(item["counties"] or []), "types": sorted(item["types"])}
        for item in sorted(items, key=lambda item: (item["date"], item["name"]))]
out = Path(sys.argv[1]) / "tasks/holiday-deadline/verifiers/holidays.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(facts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
