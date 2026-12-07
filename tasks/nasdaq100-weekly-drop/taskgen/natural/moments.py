"""Every moment a prompt could mean gives the case's EXPECTED (checked each minute of the range the prompt's words cover)."""

import importlib
import sys
from datetime import timedelta
from pathlib import Path

V = Path(sys.argv[1])  # tasks/nasdaq100-weekly-drop/verifiers
sys.path.insert(0, str(V))
import weekly_drop as w  # noqa: E402

RANGES = {  # what the prompt says -> the moments it could mean
    "001": ("2026-10-16 16:00", "2026-10-19 09:29"),  # the week ending Friday the 16th
    "002": ("2026-11-27 13:40", "2026-11-27 14:20"),  # 2 pm on Friday the 27th
    "003": ("2026-12-03 10:00", "2026-12-03 10:00"),  # the 10am snapshot on Thursday the 3rd
    "004": ("2026-01-20 04:00", "2026-01-20 09:29"),  # before the open on Tuesday the 20th
    "005": ("2026-07-06 04:00", "2026-07-06 09:29"),  # Monday the 6th, before the bell
}
for case, (first, last) in RANGES.items():
    verifier = importlib.import_module(f"verifier_{case}")
    data = w.load(case, verifier.NOTICES)
    moment, last = w.stamp(first), w.stamp(last)
    while moment <= last:
        found = w.changes(data, moment)
        lines = [f"{s} {c}%" for s, c in sorted(found.items()) if c <= -5]
        assert lines == verifier.EXPECTED, (case, moment)
        moment += timedelta(minutes=1)
    print(case, "same answer from", first, "to", last)
