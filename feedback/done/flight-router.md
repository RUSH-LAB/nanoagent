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

## Updates from student PRs

### PR #111 (aw153-rice, zf28): PI-Repl Task and Test Case Additions (aw153 and zf28)
- Merged: no: the PR breaks README.md's rule that starting files and prompts are real or realistic, never filler made for the task, and fixing it would mean rewriting the student's work: citation-field-mismatch's files/006/references.txt holds '2. Nobody AB. A paper that was never published anywhere. Not A Journal. 1999;1(1):1-2. doi:10.1234/comp580-not-a-real-paper' (it names the course), pubmed-full-text-available 006 asks about 'PMID 99999999, PMID 1234567 … One of those numbers may be a typo', and refill-too-soon's cases are 2-5 row logs each built for one rule with a sentence pointing at it. citation-field-mismatch is also the job of citations-not-on-pubmed (same author, the same DOI/ecitmatch lookup). The PR is decided whole, so this task's changes are not merged either. The code checks pass: ./run.sh check, in an uncommitted trial merge, fails only on "use-cases/ must hold exactly 001.json ... 005.json" and check with its case list widened to 001-010 in memory passes every check for each of the PR's tasks; uv run ruff check . passes
- What changed: use-cases/006-010.json and verifiers/verifier_006-010.py added (the OpenFlights files as before); skill, solver and cases 001-005 unchanged. Boston to Zermatt, BER to Reykjavik, Sydney to Halifax, Bora Bora to Svolvaer, Whistler to Seattle
- Review points it touches: Verifier, Corner cases: 009 tests the same plain-Latin spelling rule as 001. Task prompt: five more prompts
- Your update:
