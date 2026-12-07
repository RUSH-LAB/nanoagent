"""Writes city-weather's use cases and verifiers from the facts fetch.py saved (each city's first Open-Meteo geocoding
result and the archive's values there), and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import json
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from screen import screened  # noqa: E402

FACTS = json.loads((Path(__file__).parent / "facts.json").read_text())
MEASURES = {"temperature_max_c": "temperature_2m_max", "temperature_min_c": "temperature_2m_min",
            "precipitation_mm": "precipitation_sum"}
# Each case: (cities the message names, day, measure, comparison, threshold, prompt). Every named city's value is more
# than MARGIN from the threshold, so no answer turns on a reanalysis revision of a tenth or two.
MARGIN = 1.0
CASES = {
    "001": (["Bangkok", "Buenos Aires", "Santiago", "Jakarta", "Lagos", "Sao Paulo", "Sydney", "Dubai", "Cairo",
             "Delhi"],
            "2025-01-15", "temperature_max_c", "at_least", 30.0,
            "For a piece on the January heat I need to know which of these cities hit 30°C or more on 15 January 2025:"
            " Bangkok, Buenos Aires, Santiago, Jakarta, Lagos, Sao Paulo, Sydney, Dubai, Cairo and Delhi. Can you check"
            " the weather archive?"),
    "002": (["Hong Kong", "Beijing", "Seoul", "Tokyo", "Amsterdam", "London", "Mexico City", "Mumbai", "Singapore",
             "Chicago"],
            "2025-07-20", "precipitation_mm", "at_least", 20.0,
            "I'm putting together a summer storms roundup. Which of Hong Kong, Beijing, Seoul, Tokyo, Amsterdam, London,"
            " Mexico City, Mumbai, Singapore and Chicago got 20 mm of rain or more on 20 July 2025?"),
    "003": (["Sydney", "Auckland", "Jakarta", "Paris", "London", "Amsterdam", "Seoul", "Seattle", "Vancouver"],
            "2025-02-10", "precipitation_mm", "at_least", 10.0,
            "Can you look up which of our bureau cities had at least 10 mm of precipitation on 10 February 2025, snow"
            " included? They're Sydney, Auckland, Jakarta, Paris, London, Amsterdam, Seoul, Seattle and Vancouver."),
    "004": (["Amsterdam", "Beijing", "Chicago", "Dubai", "Madrid", "Seoul", "Singapore", "Stockholm", "Sydney", "Tokyo",
             "Vancouver"],
            "2025-11-18", "temperature_min_c", "at_most", 0.0,
            "Facilities wants to know which of our offices had a frost on 18 November 2025. We have offices in"
            " Amsterdam, Beijing, Chicago, Dubai, Madrid, Seoul, Singapore, Stockholm, Sydney, Tokyo and Vancouver."),
    "005": (["Buenos Aires", "Tokyo", "Jakarta", "Madrid", "Shanghai", "Seoul", "Lagos", "Istanbul", "Sydney",
             "Singapore"],
            "2025-03-03", "precipitation_mm", "at_least", 5.0,
            "Which of these cities had a wet day on 3 March 2025, meaning 5 mm or more of precipitation? Buenos Aires,"
            " Tokyo, Jakarta, Madrid, Shanghai, Seoul, Lagos, Istanbul, Sydney and Singapore."),
}
HOSTS = ["geocoding-api.open-meteo.com", "archive-api.open-meteo.com"]

inputs = {}
for case, (cities, day, measure, comparison, threshold, prompt) in CASES.items():
    for city in cities:
        assert city in prompt, (case, city)
    values = {c: FACTS[day]["auto"][c][MEASURES[measure]] for c in cities}
    near = {c: v for c, v in values.items() if abs(v - threshold) <= MARGIN}
    assert not near, (case, near)
    inputs[case] = (day, measure, comparison, threshold, cities)
    (task / f"use-cases/{case}.json").write_text(json.dumps(
        {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "hosts": HOSTS}, indent=2, ensure_ascii=False)
        + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of city-weather: {measure} {comparison} {threshold:g} on {day}, for the cities the prompt'
        ' names."""\n\n'
        "from screen import check_answer, screened\n\n"
        f"# Each city's {MEASURES[measure]} on {day} (its local day) as Open-Meteo's archive gave it at the city's first\n"
        "# geocoding result, saved once by fetch.py in the task's generator folder.\nVALUES = {\n"
        + "".join(f"    {c!r}: {v},\n" for c, v in values.items()) + "}\n"
        f'EXPECTED = screened(VALUES, "{comparison}", {threshold})\n\n\n'
        "def check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, screened(values, comparison, threshold))


def changes(label, mistake):
    found = []
    for case, (day, measure, comparison, threshold, keep) in inputs.items():
        right = screened({c: FACTS[day]["auto"][c][MEASURES[measure]] for c in keep}, comparison, threshold)
        if mistake(day, measure, comparison, threshold, keep) != right:
            found.append(case)
    assert found, label
    print(f"{label}: changes cases {found}")


SWAP = {"temperature_max_c": "temperature_min_c", "temperature_min_c": "temperature_max_c"}
changes("UTC days instead of each city's local day",
        lambda d, m, c, t, k: screened({x: FACTS[d]["GMT"][x][MEASURES[m]] for x in k}, c, t))
changes("rain_sum instead of precipitation_sum",
        lambda d, m, c, t, k: screened({x: FACTS[d]["auto"][x]["rain_sum" if m == "precipitation_mm" else MEASURES[m]]
                                        for x in k}, c, t))
changes("max and min temperature swapped",
        lambda d, m, c, t, k: screened({x: FACTS[d]["auto"][x][MEASURES[SWAP.get(m, m)]] for x in k}, c, t))
