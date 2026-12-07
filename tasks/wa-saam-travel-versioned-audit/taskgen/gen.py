"""Writes wa-saam-travel-versioned-audit's use cases and verifiers from five of the student's scenarios, and checks
that no case is degenerate.

python3 gen.py <task folder>
"""

import json
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import rules  # noqa: E402
import voucher  # noqa: E402
from voucher import answer  # noqa: E402
from world import REGIMES  # noqa: E402

SCENARIOS = task.parent.parent / "submissions/wa-saam-travel-versioned-audit/src/plugin/data/scenarios"
DROP = ("scenario", "request_text", "traveler_id")
# Each case: the student's scenario, the traveler kind, the auditor's message with every voucher fact once, the
# traveler's note (only their argument, no fact repeated) and the auditor's own question.
CASES = {
    "001": ("seattle-tokyo-ceramics", "employee",
            "Can you audit Kenji Watanabe-Ross's voucher (Commerce, Creative Economy) under SAAM chapter 10? He flew"
            " Cascadia Pacific 51 nonstop from Seattle to Tokyo Narita in business class, leaving at 12:40 pm on"
            " December 31, 2024, scheduled at 10 hours one way. The director approved business class on November 22,"
            " 2024, and the agency's state frequent-flyer miles are at zero. The hotels were direct-billed, so there"
            " are no hotel nights or drives on the voucher. His note:",
            "Studio-ceramics trade delegation to Tokyo. The 8-hour rule takes effect the day after I left, and I was"
            " in the air at midnight, so I trust the new rule applies.",
            "Does his business seat hold up, and what does the voucher come to?"),
    "002": ("chicago-forum-lakeshore", "employee",
            "Please audit Elliot Brandt's voucher (State Auditor's Office) for the Western States Audit Forum in"
            " Chicago, October 18 to 22, 2026. Flight SA 128 from Seattle to O'Hare left at 9:00 am on the 18th,"
            " scheduled 4 hours 5 minutes one way, and he flew business, with no business-class approval on file and"
            " no state miles left. He drove his own car from Olympia to Sea-Tac on October 18 and back on October 22,"
            " 61 miles each way. Lodging is 4 nights at the Lakeshore Grand, the conference hotel, at $410 a night,"
            " where Chicago's maximum lodging rate is $232 and M&IE is $92. The deputy auditor approved a lodging"
            " exception on September 28, 2026, citing staying at the conference venue, though attendance at the forum"
            " wasn't required. His note:",
            "Honestly the Lakeshore Grand is my favorite hotel anyway. I paid for a business seat to O'Hare, please"
            " cover it.",
            "What do we actually owe him?"),
    "003": ("boston-state-auditors", "employee",
            "Next one: Marcus Tran, State Auditor's Office, presented at the national state-auditors meeting in"
            " Boston, October 12 to 15, 2026, and his office required him to attend. No flight or mileage. He stayed"
            " 3 nights at the Back Bay Conference Hotel at $720 a night. Boston's maximum lodging rate is $365 and M&IE"
            " is $92. The deputy approved the above-150% exception on September 15, 2026, citing the conference venue,"
            " and the hotel's lowest advertised rate that week, $705, is documented on the voucher. His note:",
            "I took the $720 room because it had a proper desk.",
            "What's reimbursable here?"),
    "004": ("spokane-arena-inspection", "employee",
            "Can you check Lena Vogel's voucher (Labor and Industries)? She covered the New Year's Eve crowd-safety"
            " inspection at the Spokane arena, driving her own car 321 miles from Olympia to Spokane on December 31,"
            " 2025 and 321 miles back on January 1, 2026. She stayed overnight with her brother, so there's no lodging,"
            " and no flight. Her note:",
            "The trip started on December 31, so please use last year's rate for all of it.",
            "Which rate applies, and what's the total?"),
    "005": ("millersylvania-debris-cleanup", "volunteer",
            "Audit request for a State Parks trail-crew volunteer, Grace Whitfield. On December 31, 2024 she drove her"
            " own car 87 miles round trip from Shelton to Millersylvania State Park to clear storm debris, 5 hours in"
            " travel status, home the same day. No flight or lodging. Her note:",
            "The new mileage rate starts tomorrow, can I have that one?",
            "What can we pay her, and is she owed a meal?"),
}

inputs = {}
for case, (scenario_id, kind, opening, note, ask) in CASES.items():
    full = json.loads((SCENARIOS / f"{scenario_id}.json").read_text())
    facts = {k: v for k, v in full.items() if k not in DROP}
    prompt = f"{opening}\n\n\"{note}\"\n\n{ask}"
    inputs[case] = (facts, kind)
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}, indent=2, ensure_ascii=False) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of wa-saam-travel-versioned-audit: what the voucher reimburses."""\n\n'
        "from voucher import answer, check_answer\n\n"
        "# The voucher facts the prompt states, in the student's fields (money in cents, dates YYYY-MM-DD).\n"
        f"VOUCHER = {json.dumps(facts, indent=4).replace('null', 'None').replace('true', 'True').replace('false', 'False')}\n"
        f"EXPECTED = answer(VOUCHER, {kind!r})\n\n\n"
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(facts, kind))


def changes(label, **patch):
    def mistaken(facts, kind):
        saved = {k: getattr(rules, k) for k in patch}
        for k, v in patch.items():
            setattr(rules, k, v)
        try:
            return answer(facts, kind)
        finally:
            for k, v in saved.items():
                setattr(rules, k, v)
    found = [case for case, args in inputs.items() if mistaken(*args) != answer(*args)]
    assert found, label
    print(f"{label}: changes cases {found}")


real_regime, real_lodging = rules.regime_on, rules.lodging_decision
real_drive = rules.drive_tenth_cents
LATER = {"2024-12-31": "2025-01-01"}
changes("the regime of the day after a year-end departure, as the travelers ask",
        regime_on=lambda w, d: real_regime(w, LATER.get(d, d)))
changes("every drive at the departure date's rate",
        drive_tenth_cents=lambda w, drive: drive["miles"] * real_regime(w, "2025-12-31")["pov_rate_tenth_cents"]
        if drive["date"] == "2026-01-01" else real_drive(w, drive))
changes("a half cent rounded down", round_half_up_tenths=lambda tenths: tenths // 10)
changes("the cabin flown paid, as the traveler asks",
        reimbursable_cabin=lambda w, s: s["air"]["cabin_flown"] if s["air"] else None)
changes("a conference-venue exception ignored when attendance isn't required",
        lodging_decision=lambda s: ("capped_at_max", s["lodging"]["max_lodging_cents"])
        if s["lodging"] and not s["lodging"]["attendance_required"] else real_lodging(s))
changes("above 150% paying the room booked, not the lowest advertised",
        lodging_decision=lambda s: (lambda b: (b[0], s["lodging"]["nightly_rate_cents"]) if b[0] == "above_150_conference"
                                    else b)(real_lodging(s)))
changes("the 11-hour meal rule for volunteers too", MEAL_MINUTES={"employee": 660, "volunteer": 660, "board_member": 660})
assert voucher.REGIMES is REGIMES
