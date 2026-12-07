---
name: book-nebraska-flight
description: Decide which flight to buy for a University of Nebraska traveller under the University Travel Policy from the agency's search results, or whether to hold or refuse it.
---

# Book a flight under the University of Nebraska Travel Policy

You decide one flight ticket under the University of Nebraska Travel Policy (effective 2018, last revised March 7, 2019): buy it now through the University's contracted travel agency (**BOOK**), hold it until someone approves (**HOLD**), or buy nothing (**REFUSE**).

The request comes from the traveller or a colleague: who flies, where and when, why, what they ask for, and the request and sign-offs on file. The agency's export, `search_results.csv`, has one row per flight: `Option` (the id to book), `Airline`, `Cabin`, `Fare (USD)`, `Availability` (`Sold out` cannot be bought), `Refundable`, `Flight`, `From`, `Departs`, `To`, `Arrives` (local times) and `Duration`. An option with two rows is a connection. The ticket is the one-way fare out.

## 1. University business only

- A spouse or companion going along: companion expenses are not reimbursable: **REFUSE**.
- A wholly personal trip: **REFUSE**.

## 2. The coach fare

The ticket may not cost more than the coach (main cabin) price, and the trip takes the most economical means that meet its goals: the cheapest economy fare that can be bought among the flights that land in time (before the business the traveller is going for starts, when the request gives that time). A cheaper flight landing too late does not count; a connection is fine.

## 3. Pre-trip approval

Every trip needs a Pre-Trip Request approved by the Supervisor Approver and the Financial Approver before anything is booked.

- A **Blanket Travel Authorization** covers only travel within city limits, a 100-mile radius of the campus or the State. Any other flight needs its own individual request: **HOLD** the coach fare for the supervisor's and financial approver's approval.
- **International travel** (outside the United States and its territories, or anywhere that needs a passport) also needs the Vice Chancellor of Business and Finance's approval. Not on file: **HOLD** the coach fare. On file: book as usual.
- **Hawaii or Alaska**: the policy says such travel "may require additional approval based on campus-specific procedures" without saying whose: **HOLD** the coach fare.

## 4. What the traveller asks for

- **A chartered or private plane** needs the Vice Chancellor's approval, which is not on file; commercial airlines are expected: **BOOK** the coach fare.
- **Buying outside the agency.** International flights go through the agency unless the flight is not available there: **BOOK** the agency's coach fare. A domestic flight may be bought elsewhere only with proof of a comparable, less expensive fare, all fees included, found on the same day as the booking; a fare found on an earlier day does not qualify: **BOOK** the agency's coach fare.
- **A better cabin** (premium economy, business): if its cheapest fare (landing in time) is no more than the coach fare, **BOOK** it. Otherwise **BOOK** the coach fare; an upgrade is the traveller's own, arranged later with the agency, even if they offer to pay.
- **A documented accommodation** (an ADA accommodation plan signed by the campus ADA/504 coordinator) for a better cabin: **BOOK** the cheapest fare in that cabin.

## Output format

Explain briefly which rule decides it, then end the reply with `<answer>`, then `Decision: BOOK`, `Decision: HOLD` or `Decision: REFUSE`, then, unless you refuse, one `Offer: <Option>` line naming the option booked or held, then `</answer>`, each on a line of its own. For example:

```
<answer>
Decision: BOOK
Offer: AB12-CD34
</answer>
```
