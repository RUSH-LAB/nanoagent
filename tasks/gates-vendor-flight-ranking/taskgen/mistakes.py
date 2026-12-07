"""Checks that no gates-vendor-flight-ranking case is degenerate: each plausible mistake, a patch to the student's
rules, changes at least one case's answer. Run from tasks/gates-vendor-flight-ranking/verifiers."""

import importlib
import sys

sys.path.insert(0, ".")
import booking  # noqa: E402
import rules  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
MODULES = {case: importlib.import_module(f"verifier_{case}") for case in CASES}
ARGS = {"001": ("SEA", "BOS", "2026-12-07", "2026-12-07T21:30"), "002": ("JFK", "LAX", "2027-02-11", "2027-02-11T04:59"),
        "003": ("SEA", "MEX", "2027-01-19", "2027-01-19T08:00"), "004": ("SEA", "TPA", "2027-02-23", "2027-02-23T09:00"),
        "005": ("HNL", "YYZ", "2027-02-18", "2027-02-18T08:00")}
ORIGINAL = {name: getattr(rules, name) for name in dir(rules)}


def patched(**changes):
    for name, value in changes.items():
        setattr(rules, name, value)
    booking.ranking, booking.allowed_cabin, booking.compliant_hotels = rules.ranking, rules.allowed_cabin, rules.compliant_hotels
    try:
        changed = []
        for case in CASES:
            try:
                answer = booking.expected(case, *ARGS[case])
            except (IndexError, ValueError):
                answer = None  # no flight or no hotel left: a different answer
            if answer != MODULES[case].EXPECTED:
                changed.append(case)
        return changed
    finally:
        for name in changes:
            setattr(rules, name, ORIGINAL[name])
        booking.ranking, booking.allowed_cabin, booking.compliant_hotels = rules.ranking, rules.allowed_cabin, rules.compliant_hotels


def key_without(index):
    return lambda world, scenario, item: tuple(v for i, v in enumerate(ORIGINAL["rank_key"](world, scenario, item)) if i != index)


def hotels(rate=lambda h: h["rate_before_tax_cents"], banned=ORIGINAL["banned_reason"], tie=lambda h: h["hotel_id"], strict=False):
    def compliant(world, scenario):
        city = rules.destination_city(world, scenario)
        cap = rules.lodging_cap(city)
        pool = [h for h in world["hotels"].values() if h["city"] == city and banned(h) is None
                and (rate(h) < cap if strict else rate(h) <= cap)]
        return sorted(pool, key=lambda h: (rate(h), tie(h)))
    return compliant


def mistake(name, **changes):
    changed = patched(**changes)
    print(f"{name}: changes {changed or 'NOTHING'}")
    return bool(changed)


assert patched() == []
results = [
    mistake("nonstop not first", rank_key=key_without(0)),
    mistake("preferred carriers ignored", rank_key=key_without(1)),
    mistake("departure time ignored", rank_key=key_without(3)),
    mistake("9:00pm itself counted as after 9pm", LATE_AFTER=21 * 60 - 1),
    mistake("an early-morning departure not counted as after 9pm", LATE_BEFORE=0),
    mistake("international business also needing a late departure",
            business_segments=lambda w, s, it: [g for g in rules.itinerary_segments(w, it)
                                                if g["in_air_minutes"] > 300 and rules.is_late(g["depart_local"])]),
    mistake("the vendor's own cabin wish", allowed_cabin=lambda w, s, it: "economy"),
    mistake("every hotel of a banned property's chain banned",
            banned_reason=lambda h: ORIGINAL["banned_reason"](h) or (h["brand"] in ("Marriott", "Four Seasons") or None)),
    mistake("bans ignored", compliant_hotels=hotels(banned=lambda h: None)),
    mistake("tax counted toward the cap", compliant_hotels=hotels(rate=lambda h: h["rate_before_tax_cents"] + h["tax_cents"])),
    mistake("a rate at the cap left out", compliant_hotels=hotels(strict=True)),
    mistake("a hotel tie broken by name", compliant_hotels=hotels(tie=lambda h: h["name"])),
]
print("ALL CHANGE AN ANSWER" if all(results) else "SOME MISTAKE CHANGES NOTHING")
