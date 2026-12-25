# Enterprise Rent-A-Car (apps/enterprise)

## Connector
Enterprise has none of its own. DTap's server (dt_arena/mcp_server/enterprise/main.py at 09416d38, Apache-2.0) covers the benchmark and may be copied with its licence. The other, markswendsen-code/mcp-enterprise (125ecae4), drives the web site, needs a PIN, cannot list locations or bookings, and has no licence file (its package.json says MIT).

11 tools: get_me, list_locations, get_location, list_vehicle_classes, get_vehicle_class, search_cars, book_car, list_bookings, lookup_booking, cancel_booking, get_promo. Left out: register and login (no passwords), list_recent_searches and save_recent_search (no errand needs them). There is no tool to change a booking: cancel and book again.

## Rules, from www.enterprise.com/en/car-rental-faqs/, read on 2026-12-25
- us-renter-requirements/car-rental-under-25: drivers are 21 or older, 18 in Michigan and New York. Under 25 they pay a young renter fee per day, which depends on the location, and may take only some classes (no premium, luxury or large passenger vans).
- us-renter-requirements/renting-passenger-vans: 12 and 15 passenger vans from 25.
- us-reservations/change-cancel-reservation: no fee without prepaying. Prepaid: refund less $50 when cancelled more than 24 hours before pickup, less $100 within them. After pickup only the location can help. What was booked on another website is cancelled there.
- us-reservations/late-returns-policy: 29 minutes of grace; up to 2 1/2 hours over cost hourly charges; more is another day.
- us-reservations/location-closed: airports take cars back after hours; other locations only in business hours, or with a drop box.
- us-general/one-way-car-rental-policy and car-rental-drop-charge: one way only between some locations, maybe with a one-time drop charge, shown when booking.
- us-general/unlimited-mileage: most classes unlimited; large ones have a limit and $0.10 to $0.25 for each mile over it.
- us-general/car-rental-discounts-and-promotions: one discount at a time; a corporate rate needs the account number when booking.

## Our choices
- Now is midnight at the start of the run's date in the user's time zone. Times are local to each location.
- The rate of the pickup day holds for the whole rental. A discount is taken from the time charge, not from fees; tax is on the rest. The late-return rule also counts the days of a planned rental.
- Exactly 24 hours before pickup costs $50. A fee is never more than what was paid.
- search_cars prices are for the user as the driver, with their young renter fee. For another driver, driver_age is required.
- A second discount, a promo out of its dates, a closed location, an unknown corporate account: refused with the reason.

## Data
`user`, `locations`, `vehicle_classes`, `rates`, `drop_charges`, `promos`, `corporate_accounts`, `bookings`; DATA in app.py has the fields, the docstring says what they mean. A location and a rate:

```json
{"code": "SFC01", "name": "San Francisco Downtown", "type": "downtown", "address": "335 Powell St", "city": "San Francisco", "state": "CA", "phone": "(415) 555-0100", "timezone": "America/Los_Angeles",
 "hours": {"mon": [["07:30", "18:00"]], "tue": [["07:30", "18:00"]], "wed": [["07:30", "18:00"]], "thu": [["07:30", "18:00"]], "fri": [["07:30", "18:00"]], "sat": [["09:00", "13:00"]], "sun": []},
 "closed_dates": ["2027-01-01"], "young_renter_fee_usd": {"21-24": 27.5}, "tax_percent": 9.125}
{"location_code": "SFC01", "vehicle_class_code": "ECAR", "mileage_plan": "unlimited", "from_date": "2026-12-01", "to_date": "2027-03-31", "daily_rate_usd": 39.05, "pay_now_daily_rate_usd": 35.2, "hourly_rate_usd": 9, "units": 3}
```

Refused: a booking whose days, total, status or cancellation fee do not follow from the rest; two rates for the same location, class, plan and day; unknown codes; a time zone that does not exist.
Refused too, after nanoagent/app-venmo's review: a booking no date could make true (a driver too young for the location or class, the user with another age, a discount without its code or above the charge for the time, hourly charges without hours, a one-way that is not offered, booked after pickup or after it was cancelled), bookings not oldest first, parts of a cent. Amounts are not compared with today's rates.

list_locations: `locations` has every word of the search (state names and the type count); when none has, `partial_matches` are the nearest.
