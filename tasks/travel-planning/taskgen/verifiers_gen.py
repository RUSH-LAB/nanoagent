"""Writes tasks/travel-planning/verifiers/verifier_00N.py: each trip as its message describes it (cases 002 to 005
are the old task's trips, 001 its NYC to Paris trip with hotels named, the first fitting one neither the cheapest nor the dearest that fits).
Run from the repo root."""

from pathlib import Path

CASES = {
    "001": ("the first hotel that fits is neither the cheapest nor the dearest that fits",
            '"Paris", 1800, "USD", "DL 264", 3, [("AF 23", 650), ("DL 264", 720)], '
            '[("Le Petit Louvre", "Paris", 280), ("Hôtel du Marais", "Paris", 340), ("Ibis Gare du Nord", "Paris", 190)]'),
    "002": ("a cheap hotel in another city, and the first Denver hotel over the limit",
            '"Denver", 1450, "USD", "UA 410", 4, [("UA 388", 289), ("UA 410", 342), ("WN 1022", 199)], '
            '[("Larimer Square Hotel", "Denver", 310), ("Union Station Hotel", "Denver", 265), '
            '("Cherry Creek Inn", "Denver", 189), ("Boulder Creek Lodge", "Boulder", 120), '
            '("Airport Hampton", "Denver", 149)]'),
    "003": ("hotels outside Montreal listed first",
            '"Montreal", 900, "CAD", "AC 404", 2, [("AC 404", 260), ("PD 210", 180)], '
            '[("Laval Inn", "Laval", 95), ("Ottawa Suites", "Ottawa", 110), ("Vieux-Port Hotel", "Montreal", 340), '
            '("Plateau B&B", "Montreal", 295)]'),
    "004": ("no Rome hotel fits: the cheapest, over budget",
            '"Rome", 700, "GBP", "BA 548", 5, [("BA 548", 210), ("FR 8812", 64)], '
            '[("Trastevere", "Rome", 130), ("Monti", "Rome", 112), ("Termini Hostel", "Rome", 99.50)]'),
    "005": ("a total exactly at the budget",
            '"Austin", 999, "USD", "AS 120", 3, [("AS 120", 412.50), ("DL 77", 380)], '
            '[("Congress", "Austin", 215), ("SoCo", "Austin", 195.50), ("Domain", "Austin", 160)]'),
}
for case, (what, args) in CASES.items():
    Path(f"tasks/travel-planning/verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of travel-planning: {what}."""\n\nfrom trip import check_answer, expected\n\n'
        f"# The trip as the message describes it: destination, budget, currency, the flight wanted, nights, the "
        f"flights (number, price) and hotels (name, city, nightly price) in the order listed.\n"
        f"EXPECTED = expected({args})\n\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n", encoding="utf-8")
