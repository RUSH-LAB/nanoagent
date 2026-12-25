# apps/airbnb: Airbnb as a guest (spec)

**Connector.** github.com/markswendsen-code/mcp-airbnb 0.1.0 (Strider Labs), commit e807a095. Its package.json and README say MIT;
it has no licence file, so none is kept. Airbnb has no connector of its own. The most used open one, openbnb-org/mcp-server-airbnb
(583 stars, MIT), only searches and shows listings; this is the only open one found that also books, cancels, saves and messages.

**Tools, 12 of 14.** airbnb_status, airbnb_search, airbnb_get_listing, airbnb_check_availability, airbnb_get_price, airbnb_save_listing,
airbnb_get_saved, airbnb_book, airbnb_get_reservations, airbnb_cancel_reservation, airbnb_message_host, airbnb_get_reviews.
Left out: airbnb_login, airbnb_logout. Two more are our own, by the manager's decision: airbnb_get_messages and airbnb_write_review.
No tool changes a stay.

**Rules and where they come from** (airbnb.com/help/article/..., read 2026-12-25)

| Rule | Source |
|---|---|
| Booking and cancelling need `confirm`; without it, a preview | connector code |
| Full refund for 24 hours after booking, if at least 7 days before check-in and under 28 nights | 475 |
| Flexible 1 day, Moderate 5, Limited 14, Firm 30; half until 7 days before (Limited, Firm, Strict); Non-refundable | 475 |
| 28 nights or more, Firm: full until 30 days before, then the host keeps 30 nights | 475 |
| Deadlines by the listing's own check-in time and zone, 3:00 PM where it has none | 475, 169 |
| A review from the day of checkout to 14 days after; posted once both have written, or then | 13, 995 |
| Service fee back only in the free period | 3066 |
| Instant Book for less than 31 nights; else a request the host answers within 24 hours, uncharged until accepted | 523, 85 |

**Our choices.** Time stands still at midnight of the run's date in `zone`, so a request stays pending. The cleaning fee comes back
before check-in and not after. All long stays have the Firm policy. Children count towards the most guests, infants do not (no help
page settles this). Taxes and the service fee are a percentage of nights plus cleaning fee. A cancellation's preview tells the refund.

**What a case supplies** (US dollars; full form in the docstring)

```json
{"user": {"name": "Michael Scott"}, "zone": "America/New_York",
 "listings": [{"id": "1001", "title": "Cozy Green Ridge Loft", "type": "Entire loft", "location": "Scranton, Pennsylvania, United States",
               "zone": "America/New_York", "guests": 3, "beds": 2, "baths": 1.5, "price_per_night": 95, "cleaning_fee": 40,
               "tax_percent": 11.5, "policy": "Moderate", "host": "Pam", "amenities": ["Wifi", "Kitchen"], "min_nights": 2}],
 "reservations": [{"id": "HMABCDEFG1", "listing": "1001", "check_in": "2026-02-14", "check_out": "2026-02-17", "adults": 2,
                   "status": "confirmed", "booked_at": "2026-01-20T10:00:00-05:00", "price_per_night": 95, "cleaning_fee": 40, "taxes": 37.38}]}
```

A verifier reads `reservations` (status, refund, review), `wishlists` and `messages`.
