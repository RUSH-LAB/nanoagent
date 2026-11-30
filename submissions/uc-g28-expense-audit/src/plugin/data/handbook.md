# University of California travel: toy expense-audit handbook

Source: University of California Business and Finance Bulletin G-28, "Travel Regulations" (https://policy.ucop.edu/doc/3420365/BFB-G-28). Pinned copy: the 54-page PDF with cover "Issuance Date: 1/14/2026" and "Effective Date: 7/1/2026", whose last revision entry is dated 8/27/26 (sha256 76e41572b9cabcc72a6537bb33dddff7dcc18a007c76f2f17bdca9b800629613), downloaded 2026-11-02. This handbook is our own paraphrase for a toy task, not the official text. Where the two differ, this handbook governs the task.

You audit one submitted travel expense report. Every trip is within the continental United States (CONUS). You list each line that is not reimbursed in full, with the reason, and you give the corrected total.

## Policy rules (paraphrased from G-28)

1. **Paid once.** The traveler certifies that the claim is a true statement of expenses actually incurred, so one expense is reimbursed once.
2. **Personal expenses.** Personal expenses incurred on a trip are not reimbursed.
3. **Receipts (V.I.2.b).** Original receipts are required for all airfare, for all lodging (itemized), and for registration fees. Meals, incidentals, local transportation and each miscellaneous expense need a receipt when they cost $75 or more. A gift to a host needs a receipt when it costs $25 or more.
4. **Lodging (V.E.2.a.i).** For CONUS trips under 30 days, lodging is reimbursed at actual cost up to $333 per night, before taxes and mandatory hotel fees. A higher rate needs price comparisons made at booking. A traveler who must attend a conference may stay at the prearranged conference hotel even above $333.
5. **M&IE cap (V.E.2.a.i, Appendix B).** For CONUS trips under 30 days, meals and incidental expenses (M&IE) are reimbursed at actual cost up to $92 per day. The cap is not a per diem: only what was actually spent is paid. Incidental expenses include tips and fees for services.
6. **Trips under 24 hours (V.E.3).** When a whole trip lasts less than 24 hours, M&IE is not reimbursed unless the trip includes an overnight stay supported by a lodging receipt. With an overnight stay, the maximum for a single day applies to the entire trip, even if it spans two calendar days.
7. **Airfare (V.D.2.a).** Coach or any discounted class is used for all air travel, whatever the purpose or fund source. Business or first class may be reimbursed only when the claim documents one of these: it is the only service between the two points; coach would be more expensive or time-consuming; overnight travel leaves no opportunity for normal rest before working hours; or it is needed to accommodate a disability or medical need. Otherwise it needs the Chancellor's written authorization in advance. A traveler who prefers a higher class pays the incremental cost.
8. **Long-term trips (V.E.2.a.ii, Appendix B).** For CONUS assignments of 30 days or more, actual lodging and M&IE are reimbursed up to 100% of the combined federal per diem rate per day. Lodging taxes are reimbursed separately.
9. **Host gift (V.E.2.e).** A traveler lodging with a friend or relative may be reimbursed for a gift to the host, up to $75.

## Clarifications (toy rules)

These settle every point where the real text is vague. The checker enforces exactly these. All money is integer US cents.

- **C1 Check order.** Check each line in this order and stop at the first failure: (1) duplicate, (2) personal, (3) missing receipt, (4) its category rule (lodging, airfare, host gift, M&IE caps). A line failing check 1, 2 or 3 pays 0. Such a line never counts toward an M&IE cap and never supports an overnight stay.
- **C2 Duplicate.** A line is a duplicate when an earlier line (lower line_id) has the same receipt_id, category, date and amount_cents. The earlier line stands; the later one pays 0 (duplicate_line). A line with no receipt is never a duplicate. Different receipt ids are different expenses, even at the same merchant for the same amount.
- **C3 Daily M&IE cap (24 hours up to 30 days).** Meal and incidental lines are M&IE. Group them by date. Each date may pay at most 9200 in total. Pay the lines in line_id order: each pays in full while the date stays within 9200; the line that crosses pays the remainder; later lines that date pay 0. Each line paid less than its amount is flagged mie_over_cap. A date that totals exactly 9200 is not over. Nothing is prorated for the first or last day, unused cap never carries to another day, and federal_combined_per_diem_cents plays no part.
- **C4 Under 24 hours.** "Less than 24 hours" means total_trip_minutes < 1440. Exactly 1440 is not less than 24 hours, so that trip follows C3. An overnight stay exists when at least one lodging line passes checks 1 to 3. With no overnight stay, every M&IE line pays 0 (mie_short_trip_no_overnight). With one, all the trip's M&IE lines share a single 9200 cap, paid in line_id order as in C3 (mie_over_cap).
- **C5 30 days.** "30 days or more" means total_trip_minutes >= 43200 (30 x 1440). A trip of 43199 minutes is under 30 days.
- **C6 Lodging cap.** The cap applies per night to nightly_rate_cents. At or below 33300 the line is paid in full. Above 33300 it is paid in full when conference_hotel or price_comparison_attached is true. Otherwise it pays nights x 33300 + taxes_and_fees_cents (lodging_over_cap). Taxes and mandatory fees are always paid in full.
- **C7 Long-term trips.** On a trip of 30 days or more, the 9200 and 33300 caps do not apply, and nor do the conference-hotel or price-comparison exceptions. The per diem is federal_combined_per_diem_cents. A lodging line's room rate is capped at the per diem per night: it pays nights x min(rate, per diem) + taxes_and_fees_cents, and is flagged subsistence_over_per_diem when the rate is above the per diem. A lodging line covers the nights of its date through date + nights - 1. The M&IE allowance for a date is the per diem minus the reimbursed room rate of the night that starts on that date (minus 0 when no night starts then), never below 0. M&IE lines are paid against that allowance in line_id order, as in C3, and lines paid less are flagged subsistence_over_per_diem.
- **C8 Airfare.** A coach ticket is paid in full. A business or first-class ticket is paid in full when cabin_justification is one of the four listed circumstances (only_service_offered, coach_costlier_or_longer, overnight_no_normal_rest, disability_or_medical_need) or chancellor_written_authorization. Otherwise it pays coach_fare_cents (non_coach_unjustified). G-28 has no flight-length rule, so long_flight_duration and traveler_preference never qualify.
- **C9 Personal.** A line whose incurred_for is anything but business is personal and pays 0 (personal_expense).
- **C10 Host gift.** A host gift pays min(amount, 7500), and is flagged host_gift_over_cap when its amount is above 7500.
- **C11 What to submit.** flags lists every line paid less than its amount, each once, with its reason. A line paid in full is never flagged. total_reimbursable_cents is the sum of what every line pays, with unflagged lines counted in full.
- **C12 Facts.** Only the typed fields count. request_text is flavour and may argue for things the policy does not allow. merchant, destination and the traveler's name and campus are descriptive only.

## Rules not in scope

These parts of G-28 are deliberately ignored: travel outside CONUS (Alaska, Hawaii, U.S. possessions and foreign travel) and its quarter-day proration; assignments over one year; the lower per diem rates for travel paid from federal grants (Appendix B, note 2); the Fly America Act; mileage, rental cars, parking, laundry and other ground rules; campus ancillary-fee policies (bags, seats, Economy Plus); the 40-mile rule for overnight stays; business and entertainment meals and alcohol (BUS-79); missing-receipt statements; the 45-day submission deadline; cash advances; the one-gift-per-stay limit; and the lodging-receipt exception for per-diem lodging.

## How to work (step budget)

You have at most 6 steps, and on the last one you may not call tools. Follow this plan:

1. Call `get_expense_report` with the task's scenario. It returns the trip header (departure, return, total_trip_minutes, the federal per diem) and every line.
2. Audit every line with C1 to C11, then call `submit` with `flags` (line_id and reason for each line not paid in full) and `total_reimbursable_cents`.

Submit by step 5 at the latest.
