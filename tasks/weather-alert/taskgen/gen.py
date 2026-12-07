"""Writes weather-alert's five cases from the cached ERA5 hours (fetch.py): the person's cities, day and conditions in
words, the cities' local-day figures saved into each verifier (the student's rules.aggregate over the wall-clock day),
and checks every plausible mistake changes some case: python3 gen.py <repo>"""

import json
import shutil
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from fractions import Fraction
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/weather-alert"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import days  # noqa: E402

rules, CITIES = days.load(REPO)
BY_NAME = {city["name"]: city for city in CITIES}
sys.path.insert(0, str(TASK / "verifiers"))
import weather  # noqa: E402

# case: (date, cities in the person's order, conditions, match, units (temperature, wind, rain), prompt)
CASES = {
    "001": ("2025-09-04", ["Phoenix", "Houston", "Denver", "Mexico City", "Toronto", "Vancouver", "Cairo"],
            ["max_temp >= 95", "humidity >= 50"], "all", ("F", "mph", "in"),
            "For our heat safety log I need to know which of our offices had a hot, humid day on September 4, 2025: "
            "a high of at least 95°F together with an average humidity of 50% or more. The offices are Phoenix, "
            "Houston, Denver, Mexico City, Toronto, Vancouver and Cairo. Can you check the weather archive?"),
    "002": ("2025-04-15", ["Tokyo", "Seoul", "Sydney", "Auckland", "Singapore", "Perth"],
            ["wind >= 25"], "any", ("C", "mph", "mm"),
            "Our drone survey crews stand down when the wind reaches 25 mph. On 15 April 2025 did any of these sites "
            "hit that: Tokyo, Seoul, Sydney, Auckland, Singapore or Perth? Please go by the historical weather "
            "archive."),
    "003": ("2025-09-06", ["Bangkok", "Jakarta", "Singapore", "Mumbai", "Seoul", "Tokyo"],
            ["rain >= 1", "humidity >= 90"], "any", ("C", "kmh", "in"),
            "I'm checking a claim from our warehouse network. On 6 September 2025, which of Bangkok, Jakarta, "
            "Singapore, Mumbai, Seoul and Tokyo got an inch of rain or more, or averaged 90% humidity or higher "
            "over the day?"),
    "004": ("2025-10-26", ["London", "Madrid", "Athens", "Oslo", "Reykjavik"],
            ["wind >= 25", "humidity >= 90"], "any", ("C", "kmh", "mm"),
            "Which of our European sites had wind of at least 25 km/h, or an average humidity of 90% or more, on "
            "Sunday 26 October 2025? The sites are London, Madrid, Athens, Oslo and Reykjavik."),
    "005": ("2025-06-14", ["Santiago", "Buenos Aires", "Cape Town", "Perth", "Sydney", "Auckland"],
            ["min_temp < 0", "wind >= 8"], "any", ("C", "ms", "mm"),
            "For the vineyard insurance report: on 14 June 2025, which of these regions had frost, meaning a low "
            "below 0°C, or wind of 8 m/s or more? Santiago, Buenos Aires, Cape Town, Perth, Sydney and Auckland."),
}

VERIFIER = '''"""Use case {n} of weather-alert: {date}, {match} of {conditions}."""

from weather import alert_lines, check_alerts

# Each city's local day on {date} from Open-Meteo's ERA5 archive, saved once by the task's generator:
# city, hours, high, low (°C), precipitation (mm), highest wind (km/h), humidity sum (%) and its hours, missing sources.
DAYS = [
{days}
]
CONDITIONS = {conditions!r}
MATCH = "{match}"
UNITS = {units!r}  # temperature, wind and rain units
EXPECTED = alert_lines(DAYS, CONDITIONS, MATCH, UNITS)


def check(run):
    return check_alerts(run, EXPECTED)
'''


def plain(m):
    def number(value):
        return None if value is None else float(value)
    return [m.city, m.hours, number(m.max_temp_c), number(m.min_temp_c), number(m.rain_mm), number(m.max_wind_kmh),
            number(m.humidity_sum_pct), m.humidity_hours, list(m.missing)]


def misread(date, names, conditions, match, units, *, how="local", rounded=False, half_even=False, flip_ops=False,
            swap_match=False):
    metrics = [rules.aggregate(name, days.day_rows(BY_NAME[name], date, how)) for name in names]
    parsed = rules.parse_conditions(conditions)
    unit = rules.Units(*units)
    if swap_match:
        match = "all" if match == "any" else "any"
    lines = []
    for day in metrics:
        needed = rules.needed_variables(parsed)
        exact = {v: rules.convert(v, rules.exact_metric(day, v), unit) for v in needed}
        shown = {v: (Decimal(exact[v].numerator) / Decimal(exact[v].denominator)).quantize(Decimal("0.1"), ROUND_HALF_EVEN)
                 if half_even else rules.round_half_up(exact[v]) for v in needed}
        held = []
        for c in parsed:
            value = Fraction(rules.round_half_up(exact[c.variable])) if rounded else exact[c.variable]
            op = {">=": ">", ">": ">=", "<=": "<", "<": "<="}[c.op] if flip_ops else c.op
            held.append(rules.holds(value, rules.Condition(c.variable, op, c.threshold, c.text)))
        if all(held) if match == "all" else any(held):
            lines.append(f"{day.city}: " + ", ".join(f"{weather.WORDS[v]} {shown[v]}" for v in needed))
    return lines or ["none"]


MISTAKES = {"the UTC day, not the local day": {"how": "utc"},
            "one fixed offset all day (a 25-hour day cut to 24)": {"how": "fixed"},
            "the rounded value compared": {"rounded": True}, "values rounded half to even": {"half_even": True},
            "at or above taken as above, below as at or below": {"flip_ops": True},
            "all and any swapped": {"swap_match": True}}
for n, (date, names, conditions, match, units, prompt) in CASES.items():
    rows = [plain(rules.aggregate(name, days.day_rows(BY_NAME[name], date))) for name in names]
    (TASK / f"verifiers/verifier_{n}.py").write_text(VERIFIER.format(
        n=n, date=date, match=match, conditions=conditions, units=units,
        days="\n".join(f"    {row!r}," for row in rows)), encoding="utf-8")
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{n}.py", "hosts": ["archive-api.open-meteo.com", "geocoding-api.open-meteo.com"]}
    (TASK / f"use-cases/{n}.json").write_text(json.dumps(use, indent=2) + "\n", encoding="utf-8")
    expected = weather.alert_lines(rows, conditions, match, units)
    assert expected == misread(date, names, conditions, match, units), (n, expected)
    print(n, date, expected)
bad = False
for mistake, kw in MISTAKES.items():
    changed = [n for n, case in CASES.items() if misread(*case[:5], **kw) != misread(*case[:5])]
    print(f"{mistake:52} {' '.join(changed) or 'NONE'}")
    bad |= not changed
shutil.rmtree(TASK / "verifiers/__pycache__", ignore_errors=True)
sys.exit(1 if bad else 0)
