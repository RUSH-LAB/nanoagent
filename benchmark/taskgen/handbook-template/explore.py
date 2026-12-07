"""Every scenario of a handbook template submission, with its trip facts and answer key:
.venv/bin/python explore.py <repo> <task>"""

import sys
from pathlib import Path

REPO, TASK = Path(sys.argv[1]), sys.argv[2]
SUB = REPO / "submissions" / TASK
sys.path[:0] = [str(SUB / "src"), str(SUB)]
from plugin.answer import answer_key  # noqa: E402
from plugin.scenarios import scenario, scenario_ids  # noqa: E402

for sid in scenario_ids():
    s = scenario(sid)
    trip, offers, slots, key = answer_key(s)
    t = s["trip"]
    print(f"== {sid} [{s['category']}] {t['origin']}->{t['destination']} cabin={t.get('requested_cabin')} "
          f"-> {key['decision'].value} {[slots[o] for o in key['offer_ids']]} | {len(offers)} offers")
    print("   request:", s["request"])
    print("   note:", s.get("design_notes", "")[:300])
