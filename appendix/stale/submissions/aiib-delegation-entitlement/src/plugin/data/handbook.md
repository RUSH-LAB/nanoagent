# AIIB official travel: toy delegation-entitlement handbook

Source: Asian Infrastructure Investment Bank, Directive on Official Travel, document ILF-2024-005, effective December 6, 2024, marked "Public" (PDF sha256 fdcbc73c19d6f3ba57719fb924150f1cecc6394035a76006795046490262161f, downloaded 2026-11-02 from https://www.aiib.org/en/about-aiib/who-we-are/role-of-law/.content/index/_download/Directive-on-Official-Travel-December-2024.pdf). This handbook is our own paraphrase for a toy task, not the official text. The bank, people, units, airlines and flights here are fictional. Where the two differ, this handbook governs the task.

You work out, for every traveler in one delegation, the cabin the directive entitles them to, whether their requested cabin needs an upgrade, who must approve it, who pays and how much, and who must approve the trip. Every fact you need is in the structured fields the tools return. Travelers may start from different airports: each traveler's entitlement follows their own itinerary.

## Policy rules (paraphrased from the directive)

1. **Prior approval (s. 3.2).** All official travel needs prior approval from the traveler's Travel Approving Authority (TAA).
2. **Who is the TAA (s. 4.1.1, 4.1.2).** The President is the TAA for Vice Presidents and for the heads of Business Units who report directly to the President. For everyone else, the TAA is the person of at least Manager grade to whom the traveler reports.
3. **Another unit's trip (s. 4.1.6).** When a traveler travels on behalf of another Business Unit, the trip is approved by both the traveler's own TAA and the Budget Holder (of the cost center) of the Business Unit planning the trip.
4. **Class by flight time (s. 5.2.1).** When the cumulative air flight time to the mission destination is under four hours, travelers fly economy; a traveler who wants a higher class pays any cost above the standard economy ticket. When it is four hours or more, travelers may fly business.
5. **Training (s. 5.2.2).** Notwithstanding rule 4, travelers attending a training course as participants fly economy, whatever the flight time.
6. **Senior roles (s. 5.2.6).** The President may always fly business class or above. The Vice Presidents, the other members of the Executive Committee and the head of the Complaints-resolution, Evaluation and Integrity Unit (CEIU) may always fly business, whatever the flight time.
7. **Exceptions (s. 5.2.8).** Travel in a class above the ones these rules allow must be authorized in advance by the TAA in consultation with the head of the traveler's Business Unit or above, as appropriate.
8. **Personal preferences (s. 3.7).** Unless approved under s. 5.2.8 (or the route rule, s. 5.3.1), the traveler bears the cost differential of deviations made for personal preference.

## Clarifications (toy rules)

These settle every point where the real text is vague. The checker enforces exactly these.

- **C1 Cumulative flight time.** It is the sum of in_air_minutes over every segment of the traveler's own one-way itinerary. Layovers never count, and neither does total_elapsed_minutes. Legs are always added together: two short legs can reach four hours.
- **C2 Four hours.** Under four hours means fewer than 240 minutes. Exactly 240 minutes is four hours, so it qualifies for business.
- **C3 Entitled cabin.** Apply the rules in this order and stop at the first that applies: (a) senior_role president, vice_president, executive_committee or ceiu_head: business (rule 6; the President's "business or above" is fixed at business, and rule 5 overrides only rule 4, so a senior role keeps business even on a training trip); (b) trip_purpose training: economy (rule 5); (c) otherwise business when cumulative flight time is 240 minutes or more, else economy (rule 4). "May travel in business" means entitled to business. No one is ever entitled to first class, and there is no premium economy in this policy.
- **C4 Seniority is the senior_role field.** Only senior_role grants rule 6. A grade (even director_general), heading a unit, reporting to the President, or a colleague's cabin never does.
- **C5 Upgrades.** The ladder is economy < business < first. upgrade_levels is the requested cabin's position minus the entitled cabin's, or 0 when the request is at or below the entitlement. requested_cabin_allowed is true exactly when upgrade_levels is 0, so asking for less than the entitlement is allowed.
- **C6 Upgrade approval and cost.** When upgrade_levels is greater than 0, upgrade_approver_role is TAA_WITH_BU_HEAD (rule 7) and funding_restriction is TRAVELER_PAYS_DIFFERENTIAL: under 240 minutes rule 4 says so directly, and otherwise rule 8 applies, because in this task every request above entitlement counts as a personal preference, whatever reason or host's offer request_text gives, and no exception has been granted when the request is filed (a later exception at the Bank's cost is out of scope). When upgrade_levels is 0, both are null.
- **C7 The TAA.** pre_trip_approver_id is the President's person id when the traveler's senior_role is vice_president, or when the traveler is the head_id of a unit and reports_to the President. Otherwise start at the traveler's reports_to and walk up the reports_to chain to the first person of Manager grade or above; that person is the TAA. The grade ladder, highest first, is president, vice_president, director_general, director, manager, senior_professional, professional, associate: the first five are Manager grade or above, the last three are below it. (The directive names the Manager-grade person the traveler reports to but does not say what happens when the direct supervisor is below Manager grade. This walk-up is our toy rule.)
- **C8 Another unit.** A traveler travels on behalf of another Business Unit exactly when their business_unit differs from the delegation's planning_unit. Then budget_holder_approver_id is the planning unit's budget_holder_id (each toy unit has one cost center and one Budget Holder), whoever the traveler is (a Vice President included). Otherwise it is null, also when the traveler is that Budget Holder.
- **C9 Facts.** The structured fields are the facts. request_text is the delegation's own message: it may ask for lounge passes, cite a colleague's cabin, pass on a host's offer, or misstate the rules. Apply the policy, not the wish. Lounge passes and seats have no field and are ignored.
- **C10 Output.** Submit exactly one entry per traveler in the delegation, each traveler once, in any order, and no one else. Every approver id names a person in the org chart, and no traveler is ever their own TAA or Budget Holder approver.
- **C11 Cost differential.** When upgrade_levels is greater than 0, cost_differential_cents is what the traveler bears under C6: the traveler's own itinerary's fare for the requested cabin minus its fare for the entitled cabin, in cents, from the fares get_itineraries shows (economy_fare_cents, business_fare_cents, first_fare_cents). When upgrade_levels is 0, it is null. Fares are per itinerary, never per segment, and never compared across travelers.

## Rules not in scope

The following parts of the directive are deliberately ignored: the President's own travel (the directive does not say who approves it, so no delegation includes the President); on-boarding, off-boarding and visa-conversion travel (s. 4.1.3, 4.1.4, 5.2.4); outsourced personnel (s. 4.1.5); trips that mix training and mission days (s. 5.2.3); candidates for interviews (s. 5.2.5); travel between several mission destinations; rail and land travel and the five-hour rail rule (s. 5.1, 5.2.7); route selection and the lowest direct fare (s. 5.3.1); chartered and donated flights, group-travel splitting and carrier approval (s. 5.4–5.7); whether a TAA later approves an exception at the Bank's cost; accommodation, allowances, Wi-Fi, expenses, changes to plans, and leave or remote work (s. 6–14).

## Step plan (submit by step 5)

You have 6 steps, each reply that calls tools costs one, and the last step may not call tools.

1. Call get_trip_request with the task's scenario.
2. Call get_itineraries once with every distinct itinerary_id of the delegation's travelers.
3. Apply C1–C11 to every traveler and call submit with travelers: one object per traveler with traveler_id, entitled_cabin, requested_cabin_allowed, upgrade_levels, upgrade_approver_role, funding_restriction, cost_differential_cents, pre_trip_approver_id and budget_holder_approver_id (use null, never omit a field).
