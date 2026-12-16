# [ ] weather-alert

Author: sahiljoshi515
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: web research, weather

Difficulty: Medium
  - Reason: Each city's day is its own local day, so hours must be converted to its time zone (23 or 25 hours on a daylight saving day), units converted exactly (°F, mph, m/s, inches), and values right on the threshold judged correctly (Phoenix at exactly 95.0°F); a city with missing hours cannot be judged

Skill summary: Someone asks which of their cities met certain weather conditions on a past day (a high of 95°F or more, wind of 25 mph, an inch of rain, frost); it looks up each city's real hourly weather for that day in a free public archive (Open-Meteo), using the city's own local day, and says which cities met them; for example, of seven offices checked for a high of at least 95°F with 50% average humidity on September 4, 2025, only Phoenix (95.0°F, 51.9%) and Cairo (95.0°F, 57.2%) qualify

Background (non-technical general description): Open-Meteo is a free, open weather data service, and ERA5 is a widely used global record of past weather produced by the European Centre for Medium-Range Weather Forecasts. People such as event planners, farmers or insurers may want to know whether a city reached a given temperature, rainfall or wind level on a past day. The task asks for that check from the archive

## [ ] Task prompt

- Example: For our heat safety log I need to know which of our offices had a hot, humid day on September 4, 2025: a high of at least 95°F together with an average humidity of 50% or more. The offices are Phoenix, Houston, Denver, Mexico City, Toronto, Vancouver and Cairo. Can you check the weather archive?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Both
  - Reason:
    - Why custom: It follows the team's own choice of data: Open-Meteo's ERA5 archive, the first geocoding result for each city, the city's own local day and the exact conversions
    - Why bundle: Anyone who checks past weather for a list of cities can use it, and it can work together with other skills
- Unique and specific to the task prompt: No
  - Reason: It works for any past-day weather question over any cities and conditions, not just this prompt
- Reasonable: Yes
  - Reason: People check past weather for safety logs, insurance reports and site planning
- Why this specific skill: The result depends on which archive, which model and which day boundary are used, and the skill fixes all three
- Could other common skills do it: No
  - Reason: Other common skills do not know to use ERA5, the city's local day (23 or 25 hours on clock-change days) or the exact unrounded comparison, so their answers could differ at the thresholds

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks the cities that meet the conditions and their values. The expected answer is computed by evaluate() in rules.py from each city's day figures pasted into the verifier (saved once from ERA5), with exact Fraction and Decimal arithmetic. The line format (city, measures in the order high, low, rain, wind, humidity, one decimal half up, none) is stated in the skill's Output format. The pasted figures are a saved copy, so a later change in the live archive would not be seen
- Too vague, what it would miss: Not too vague; every line is compared exactly (city name, each measure word and value), and the line order and the count of lines must match
- Corner cases: Cases 002 and 004 sit on thresholds (Tokyo 40.2 km/h is 24.98 mph, London 25.4 km/h), which the exact arithmetic handles. A city written differently from the prompt (for example "Mexico City, Mexico") or a value written as 104.20 is rejected even if the reading is right

Feedback from human on verifiers:

TBA
