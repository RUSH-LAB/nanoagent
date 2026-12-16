# [ ] quake-finder

Author: Zheshao Sun (Easy-Bob)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, earthquake catalog

Difficulty: Medium
  - Reason: The agent has to query the USGS catalog itself, then apply the exact limits: the year in the city's local time (Tokyo's 1995 starts at 15:00 UTC on December 31, 1994), a magnitude of exactly the minimum counting, and the distance measured from the city's point, where quakes near the edge of the radius decide the count

Skill summary: Someone preparing a talk, an article, an insurance form or a class asks which earthquakes hit near a city in a given year; it looks them up in the USGS's public earthquake catalog, keeps those strong enough and close enough, counting the year in the city's own time zone, and names the largest and the closest; for example, Kathmandu in 2015 had six quakes of magnitude 6.0 or more within 300 km, the largest the 7.8 Gorkha earthquake of April 25

Background (non-technical general description): The USGS, the US Geological Survey, runs a public Earthquake Catalog that lists recorded earthquakes worldwide with their time, location and magnitude. People such as teachers, journalists, emergency planners and speakers use it to see what earthquakes happened near a given city. The task fixes a small set of cities and asks for results by the city's local calendar year

## [ ] Task prompt

- Example: I'm giving a talk at our ward's community centre about living with earthquakes in Tokyo, and I want to open with 1995, the year of Kobe. Kobe is too far away to count, I know, but what did Tokyo itself get that year? Every quake of magnitude 5 or bigger within 200 km of the city, from the USGS catalogue, and point out the biggest and the nearest.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone asking about earthquakes near a city can use it, and it can work together with other data skills
- Unique and specific to the task prompt: No
  - Reason: It works for any of the eight cities, year, radius and magnitude
- Reasonable: Yes
  - Reason: People ask how many quakes hit near a city in a year, for talks, insurance forms and teaching
- Why this specific skill: The exact city points, local-year bounds, distance rounding and tie rules decide which quakes count
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Partly
  - Reason: It checks the count, ids, largest and closest the prompt asks for, and the format is in the skill. The expected answer is computed by the rules in quakes.py from catalog events pasted into each verifier, not from the live USGS catalog the agent queries
- Too vague, what it would miss: Not too vague; it compares the count and every id exactly, in order
- Corner cases: The catalog can change after the events were saved (a revised magnitude or location, a new event), and then a right live answer would be rejected. Spaces around the colon and commas are forgiven, other spacing is not

Feedback from human on verifiers:

TBA

## Updates from student PRs

### PR #53 (Easy-Bob, zs56): Tasks: use cases 006-010 for four tasks and the new transit-fare-check task (zs56)
- Merged: yes
- What changed: added use cases 006-010 (saved USGS event lists for Taipei (Chi-Chi 1999 aftershocks), Reykjavik twice, Tokyo 2005, Honolulu 2006; they include an empty year, a quake that falls in the next year in local time and one exactly at the minimum magnitude; files and verifier_006.py-010.py). Skill, cases 001-005 and the solver unchanged.
- Review points it touches:
  - Task prompt / Difficulty: the review says the agent queries the USGS catalog itself; the new cases attach saved event lists. PR's Codex pilot 10/10 right, 3.6 mean tool calls.
- Your update:
