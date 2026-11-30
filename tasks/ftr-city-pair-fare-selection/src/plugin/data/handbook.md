# Federal air fares and M&IE: toy booking handbook

Sources: the Federal Travel Regulation, 41 CFR Part 301-10 (sections 301-10.100, 301-10.110 and 301-10.111) and Part 301-11 (sections 301-11.1 and 301-11.20), eCFR text up to date as of 2026-10-29 (https://www.ecfr.gov/current/title-41/subtitle-F/chapter-301/subchapter-B/part-301-10 and https://www.ecfr.gov/current/title-41/subtitle-F/chapter-301/subchapter-B/part-301-11), numbering of FTR Case 2025-05 (90 FR 56893, 8 Dec 2025); the GSA City Pair Program FY2027 awards file (https://www.gsa.gov/system/files/awards_2027.csv, downloaded 2026-11-02, sha256 d94f1c71c601caac504e34f0a9f236a49161235e0a7c3a940cf0a7a93b4bca21); and GSA FY2027 per diem M&IE rates (Per Diem Bulletin FTR 27-01). This handbook is our own paraphrase for a toy task, not the official text. Where the two differ, this handbook governs the task.

You price one one-way outbound flight and the trip's meals and incidental expenses (M&IE) for a traveler, then submit the answer. The fares come from a dated snapshot of real FY2027 City Pair awards.

## Policy rules (paraphrased)

1. Employees of a federal agency must use a contract City Pair fare for scheduled air travel unless a listed exception applies (301-10.110(a)).
2. When the contract carrier offers both a capacity-controlled coach fare (_CA) and an unrestricted coach fare (YCA), the lower-cost _CA must be used when it is advantageous and meets mission needs (301-10.110(b)).
3. Employees of the District of Columbia government are not eligible for contract fares, except employees of the District of Columbia Courts (301-10.110(c)).
4. Contractors may not use contract fares for travel under their contracts (301-10.111(f)).
5. A non-contract fare may be authorized when a non-contract carrier offers the general public a lower fare that lowers the total trip cost (fare, lodging, meals and related costs). This does not apply when the contract carrier offers the same or a lower fare, or when the cheaper fare is one sold only to government travelers (YDG, MDG, QDG, VDG and similar) (301-10.111(c)). Preferring a carrier is never an exception (301-10.111(g)).
6. Coach is the norm. When the origin or the destination is outside the continental US (OCONUS), premium economy may be authorized when the scheduled flight time, including stopovers and changes of planes, is in excess of eight hours, and business class when it is more than 14 hours (301-10.100(h), (i)). Agencies start with the lowest class above coach.
7. City Pair fares are one-way and valid in either direction. GSA lists each pair once, with its two codes in alphabetical order: airport codes for domestic travel, city codes for international travel.
8. M&IE: none for travel status of 12 hours or less (301-11.1(c)). More than 12 but less than 24 hours: 75 percent of the M&IE rate for each calendar day in travel status. 24 hours or more: 75 percent on the first and last days, 100 percent on each full day between (301-11.20(a)).

## Clarifications (toy rules)

These settle every point where the real text is vague. The checker enforces exactly these.

- **C1 Facts.** The structured fields of the trip request are the facts. The request text may ask for things policy forbids, may misstate a rule, and may name a carrier preference, so apply the policy, not the wish.
- **C2 Eligibility.** federal_civilian and dc_courts travelers may use contract fares. contractor and dc_government travelers may not: submit decision not_eligible with carrier, fare_type, max_authorizable_cabin and mie_total_cents null and fare_cents 0. (This task prices nothing else for them.)
- **C3 Route codes.** A trip is domestic when both endpoints' country is US. Look up a domestic trip by the two airport codes (code) and any other trip by the two city codes (city_code). lookup_city_pair accepts the two codes in either order and normalizes the key. A pair the snapshot does not hold is not_a_contract_pair. Every trip in this task has a contract pair under the right codes; another airport's pair never counts, however cheap.
- **C4 Award in effect.** Use the award whose effective_date ≤ travel_date ≤ expiration_date, both ends included. Exactly one award is in effect for every trip here. Another award of the same pair, outside its dates, never counts.
- **C5 Cabin ceiling.** max_authorizable_cabin is business when the trip is OCONUS (origin.conus or destination.conus is false) and scheduled_journey_minutes is greater than 840; else premium_economy when OCONUS and greater than 480; else economy. Exactly 480 or exactly 840 does not qualify. scheduled_journey_minutes already includes stopovers and changes of planes: never use a single segment's in_air_minutes or a sum of them. "Can authorize" is treated as authorized.
- **C6 Cabin to book.** Take the lower, on the ladder economy < premium_economy < business < first, of requested_cabin and the ceiling. If the award in effect has no fare (null) in that cabin, step down to the next lower cabin that has one. Premium economy books _CP, business books _CB (business_fare_cents), economy follows C7.
- **C7 Economy fare.** Book _CA when ca_seats_available is true and the award has a _CA fare (ca_fare_cents not null); otherwise book YCA. A null _CA is "no such fare", never a $0 fare. A request for the flexible YCA fare does not override this.
- **C8 Non-contract exception.** Consider it only when public_fare_offer is not null and C6 gives economy. Use the offer, with decision use_non_contract_fare, fare_type non_contract, carrier and fare_cents from the offer, exactly when all three hold: restricted_to_government is false; offer fare_cents < the contract fare from C7 (equal is not lower); and offer fare_cents + added_trip_costs_cents < the contract fare. Otherwise book the contract fare. The agency authorizes whenever all three hold.
- **C9 M&IE.** For an eligible traveler, mie_total_cents is null when per_diem.mie_rate_cents is null (an OCONUS location). Otherwise, with rate R, minutes M = travel_status_minutes and days D = calendar_days: M ≤ 720 gives 0; 720 < M < 1440 gives 75% of R × D; M ≥ 1440 gives 2 × (75% of R) + (D − 2) × R. 75% of every rate here is a whole number of cents. Meal deductions are out of scope.
- **C10 Output.** Price only the one-way outbound flight. fare_cents is the booked fare in cents (GSA lists whole dollars; the lookup has already converted them). max_authorizable_cabin is the C5 ceiling even when a lower cabin is booked. Use the carrier of the award in effect (or of the offer under C8).

## Rules not in scope

The following are deliberately ignored:

- the old rule against using contract fares for personal travel, which is not in the current FTR or GSA text (it appears only in older CFR editions);
- exceptions 301-10.111(a), (b), (d) and (e): no contract seats in time or extra lodging, schedules outside working hours, rail, groups of 10 or more;
- the seat-availability condition of 301-10.111(c)(1): a public fare offer here is taken to have seats at the offered fare, so C8 weighs only its price, restriction and added costs;
- the other grounds for above-coach travel in 301-10.100 (medical, security, coach-only service, non-federal payment, cost savings, urgent missions, health standards, agency mission, rest periods) and first class under 301-10.100(j);
- the return flight, ticket purchase, changes and refunds;
- lodging per diem, meal deductions (301-11.21), OCONUS per diem rates and the reduced or actual-expense methods;
- _CN fares (GSA awarded none for FY2027) and the undocumented AWARDED_SERV column;
- Fly America, carrier code-shares and baggage.

## Step plan (submit by step 5)

You have 6 steps, each tool call costs one, and the last step may not call tools.

1. Call get_trip_request with the task's scenario.
2. If employer_type is contractor or dc_government, submit not_eligible now (C2).
3. Otherwise call lookup_city_pair once with the two codes C3 gives.
4. Pick the award in effect (C4), apply C5–C9, and call submit with decision, carrier, fare_type, fare_cents, max_authorizable_cabin and mie_total_cents.
