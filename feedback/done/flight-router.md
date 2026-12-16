# [ ] flight-router

Author: ZhouxiangFang
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: search, flight routing

Difficulty: Medium
  - Reason: The files are large (about 7,700 airports and 67,000 routes), so the agent has to write a short search program; the care is in reading the files right: a city name can mean several airports or countries, Tromsø is matched as Tromso, a flight goes one way only, and rows with stops are not flights

Skill summary: Given two free data files listing the world's airports and the flights between them (OpenFlights), it finds how to get from one city or airport to another with the fewest flights, for example Tromso to Ushuaia in 4 flights through Alicante, Amsterdam and Buenos Aires, or says why no way exists (no such city, no flights there, no connection)

Background (non-technical general description): OpenFlights is a free, well-known pair of data files listing the world's airports and the flights airlines run between them. Travellers, students and bloggers use it to answer questions like "how few flights does it take to get from here to there, and through where?", for a far-away trip, a remote island or a class assignment

## [ ] Task prompt

- Example: I've got this daydream of flying from the top of the world to the bottom, Tromso to Ushuaia. I downloaded the OpenFlights airport and route files to play with it. Going by those, what's the fewest flights it would take, and which way?
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone planning a trip can use it, and it can work together with other travel skills
- Unique and specific to the task prompt: No
  - Reason: It works for any two places in the OpenFlights files, not just Tromso to Ushuaia
- Reasonable: Yes
  - Reason: People do ask how few flights it takes to reach a far-away place, and OpenFlights is the common free data for it
- Why this specific skill: It says how to read the public OpenFlights files (which rows are airports and flights, that a flight goes one way, how a city name finds its airports) so the answer is exact
- Could other common skills do it: N/A
  - Reason: This skill is already general

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks what the prompt asks for: the fewest flights and a route. The expected result comes from a solver in verifiers/ (checks.py expected and route.py shortest) run on the case's own airports.dat and routes.dat. Any route with the fewest flights is accepted after route_problem checks that every flight exists. The Result, Flights and Route lines it enforces are all in the skill's Output format
- Too vague, what it would miss: Not too vague; it compares the result words and the flight count exactly and checks every flight of the route against routes.dat, so a route with a made-up or backwards flight fails
- Corner cases: None found; a three-letter place written in lowercase would be read as a city name (checks.py resolve), but no case does that

Feedback from human on verifiers:

TBA
