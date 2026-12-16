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

### AI review of the current version

_Written by AI on 2026-12-16 against the task after the PRs; not yet checked by staff._

| Field | Before (staff review, old version) | Now (current task) |
|---|---|---|
| Decision | done | Still holds: the PR only added cases 006-010 and their verifiers; skill, `found.py`, `quakes.py` and 001-005 are unchanged (`git diff 5e473e8e4 HEAD` touches only the ten new files). |
| Task prompt | Natural (Tokyo 1995 talk) | Natural: 006 "My grandmother lived through the Chi-Chi earthquake in 1999 and says the shaking went on for weeks afterwards..." gives a real reason. 009 ("Reykjanes swarm 2021: the USGS quakes of magnitude 5 and up within 100 km of Reykjavik...") is a terse note but still something a person would type. No files attached: the agent still queries the live catalog (the PR note's "attach saved event lists" means the lists pasted in the verifiers). |
| Skills | Bundle; eight cities, local-year bounds, haversine rounded to 3 decimals, tie to the earlier quake | Unchanged. All five new cities (Taipei, Reykjavik, Tokyo, Honolulu) are in its table (`SKILL.md` "The cities"). |
| Verifier | Code computes the answer with quakes.py from events pasted in each verifier, not the live catalog | Same design for 006-010 (`verifier_006.py`-`verifier_010.py` call `answer(...)` on their own `EVENTS`); no rule beyond the skill. `./run.sh check task=quake-finder` fails only on the 001-005 count line. |
| Use cases | 001-005 | 001-010. Each new case has a real limit that decides it: 007 is empty because the only M5.1 (usp000hnfb) is 117.0 km from Reykjavik; 008 includes usp000dcam at 2004-12-31 20:13 UTC = 2005-01-01 05:13 JST; 010 includes an M5.0 exactly at the minimum (hv5539979); 009 drops an M4.9 and an M5.0 at 110.3 km. Weak: 008 repeats 001's parameters (Tokyo, M5.0, 200 km) with another year, and 007/009 share Reykjavik, M5.0, 100 km; 006 is one aftershock sequence (8 of 9 quakes within 5 days of Chi-Chi) and 010 is trivial once the 300 km radius is applied (all 3 saved events qualify). |
| Difficulty | Medium | Medium, unchanged; no new case puts a quake within a few km of the radius (closest is Taipei 192.6 km of 200). |

- Open points from the staff review:
  - Saved events vs. the live catalog: still open, and now for ten cases. Each verifier's `EVENTS` is a snapshot (e.g. `tasks/quake-finder/verifiers/verifier_008.py:8-26`); a later USGS revision of a magnitude, location or a new event would make a correct live answer fail.
  - Spacing tolerance: unchanged; `found.py` forgives spaces around the colon and commas only (`check_answer`).
- New problems: none beyond the parameter repeats named under Use cases.
- **Suggested decision: done** — the PR adds five cases under the unchanged skill and verifier, each with a code-computed answer that a real limit (local year, exact minimum, radius) decides; the catalog-drift point stays as before.
