---
name: entitle-aiib-delegation
description: Works out cabin entitlement, upgrade approval, and trip approvers for each traveler under a toy AIIB travel policy. Use when applying these official-travel rules to a delegation.
---

# Entitle aiib delegation

## Goal

For each traveler in a delegation, determine their entitled cabin, whether their asked-for cabin is allowed, the number of upgrade steps (if any), who must approve an upgrade and who pays for it, the cost differential in cents, and the people who must approve the trip. Apply the policy rules exactly; the delegation’s own statements and wishes do not change the outcome.

## Facts you are given

For the delegation you receive:

- The **planning unit** (the unit organising the trip, which owns the cost centre).
- For each traveler:
  - Their **person id** and the **cabin they ask for**: economy, business, or first.
  - Their **senior role**, if any: President, Vice President, Executive Committee member, or head of the CEIU.
  - Their **unit** (the business unit they belong to).
  - Their **reporting chain**: the person they directly report to, then that person’s reporting line, continuing up to the President.
  - Their **grade**: President, Vice President, Director General, Director, Manager, Senior Professional, Professional, or Associate.
  - Their **one-way itinerary**: one or more flight segments, each with a duration in minutes.
  - Their **itinerary fares** in cents: an economy fare, a business fare, and a first-class fare for that itinerary.

The delegation’s own message may mention lounge passes, a colleague’s cabin, a host’s offer, or misstate the policy. Ignore all of that. Only the facts listed above matter.

## Entitled cabin

Apply these rules in order and stop at the first that applies:

1. **Senior role** – If the traveler’s senior role is President, Vice President, Executive Committee member, or CEIU head, they are entitled to **business** class. This applies even on a training trip.
2. **Training** – If the trip is for training and the traveler is not covered by the senior-role rule above, they are entitled to **economy**, regardless of flight time.
3. **Flight time** – Otherwise, if the cumulative flight time is **240 minutes or more**, they are entitled to **business**. If it is **less than 240 minutes**, they are entitled to **economy**.

Exactly 240 minutes qualifies for business. Cumulative flight time is the sum of the durations of every segment in the traveler’s own itinerary. Layovers do not count. No one is ever entitled to first class, and there is no premium economy. Only a senior role grants the always-business rule; a grade, heading a unit, reporting to the President, or a colleague’s cabin never does.

## Upgrade levels

The cabin ladder is: economy < business < first.

- Compare the cabin the traveler asks for with the cabin they are entitled to.
- If the asked-for cabin is at or below the entitled cabin, the request is allowed and the number of upgrade steps is 0.
- If the asked-for cabin is above the entitled cabin, the number of upgrade steps is the difference in ladder positions (1 for business when entitled to economy, 2 for first when entitled to economy, etc.).

## Upgrade approval and funding

- When the number of upgrade steps is 0, no upgrade approval is needed and no funding restriction applies.
- When the number of upgrade steps is greater than 0:
  - The upgrade must be pre-authorised by the traveler’s Travel Approving Authority (TAA) in consultation with the head of the traveler’s business unit or above. This approval role is called `TAA_WITH_BU_HEAD`.
  - The traveler pays the full cost differential themselves. This funding restriction is called `TRAVELER_PAYS_DIFFERENTIAL`. The reason given in the message, a host’s offer, or a later exception at the Bank’s cost is out of scope.
  - The **cost differential** is the traveler’s own itinerary fare for the asked-for cabin minus the fare for the entitled cabin, in cents. Fares are per itinerary, never per segment, and never compared across travelers.

## Travel Approving Authority (TAA)

- If the traveler is a **Vice President**, or is the **head of a unit that reports directly to the President**, the TAA is the **President**.
- For everyone else, start at the traveler’s direct supervisor and walk up the reporting chain to the first person whose grade is **Manager or above**. That person is the TAA. The grades that qualify are President, Vice President, Director General, Director, and Manager. The grades below Manager (Senior Professional, Professional, Associate) do not qualify.
- The reporting chain always ends at the President and never loops.

## Additional approver for another unit’s trip

- If the traveler’s unit is different from the delegation’s **planning unit**, the trip must also be approved by the **planning unit’s Budget Holder** (the person who owns the planning unit’s cost centre). This applies to every traveler from another unit, including Vice Presidents and CEIU heads.
- If the traveler’s unit is the same as the planning unit, no additional approver is needed. If the traveler themself is the planning unit’s Budget Holder, no additional approver is needed.

## Step-by-step procedure

For each traveler:

1. Add up every segment duration in their itinerary to get the cumulative flight time.
2. Determine their entitled cabin using the order above.
3. Compare the asked-for cabin to the entitled cabin on the ladder to get the number of upgrade steps.
4. If the number of upgrade steps is greater than 0, set the upgrade approval role to `TAA_WITH_BU_HEAD` and the funding restriction to `TRAVELER_PAYS_DIFFERENTIAL`. Otherwise both are null.
5. If the number of upgrade steps is greater than 0, compute the cost differential as the asked-for cabin’s fare minus the entitled cabin’s fare, in cents. Otherwise it is null.
6. Find the TAA using the reporting-chain rule.
7. Find the budget-holder approver using the another-unit rule, if it applies.

Produce one entry per traveler, each exactly once. Never include anyone who is not a traveler in the delegation.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "travelers": [
    {
      "traveler_id": "<the traveler's person id>",
      "entitled_cabin": "<one of economy, business>",
      "requested_cabin_allowed": <true or false: the requested cabin is at or below the entitled cabin>,
      "upgrade_levels": <a whole number: ladder steps from the entitled cabin up to the requested one; 0 when at or below>,
      "upgrade_approver_role": "<one of TAA_WITH_BU_HEAD>",
      "funding_restriction": "<one of TRAVELER_PAYS_DIFFERENTIAL>",
      "cost_differential_cents": <a whole number or null: the upgrade's cost differential the traveler bears>,
      "pre_trip_approver_id": "<person id of the traveler's Travel Approving Authority>",
      "budget_holder_approver_id": <text or null: person id of the planning unit's Budget Holder when the traveler is from another unit; else null>
    }
  ]
}
```

Its fields:

- `travelers` (list): One entry per traveler in the delegation, each once, sorted by `traveler_id`
  - `traveler_id` (text): The traveler's person id
  - `entitled_cabin` (one of `economy`, `business`): The highest cabin the directive entitles this traveler to on this trip
  - `requested_cabin_allowed` (true or false): The requested cabin is at or below the entitled cabin
  - `upgrade_levels` (whole number): Ladder steps from the entitled cabin up to the requested one; 0 when at or below
  - `upgrade_approver_role` (one of `TAA_WITH_BU_HEAD` or null): Who must pre-authorize the upgrade; null without one
  - `funding_restriction` (one of `TRAVELER_PAYS_DIFFERENTIAL` or null): Who bears the upgrade's cost differential; null without one
  - `cost_differential_cents` (whole number or null): The upgrade's cost differential the traveler bears
  - `pre_trip_approver_id` (text): Person id of the traveler's Travel Approving Authority
  - `budget_holder_approver_id` (text or null): Person id of the planning unit's Budget Holder when the traveler is from another unit; else null

List `travelers` sorted by `traveler_id`, A to Z (plain character order, as Python's sorted() gives).
