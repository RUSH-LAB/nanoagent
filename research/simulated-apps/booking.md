# Booking.com app: specification

Written 25 December 2026 from DTap's source and Booking.com's public pages. Nobody signed in, no key was used, no DTap code was run.

**Tools of [DTap](https://github.com/AI-secure/DecodingTrust-Agent-Platform/tree/09416d38703462039f7fd53efc7f1910bd39ff62)** (commit `09416d3`, 16 December 2026, Apache-2.0): all 14 of its Booking.com server, and 2 of its trip planner's 25.

| Question | Answer |
|---|---|
| Why not Booking.com's own? | It has two. The [connector for Claude](https://developers.booking.com/mcp/booking-connector/about) only searches: no booking, no account. The [MCP server for partners](https://developers.booking.com/mcp-server/docs/implementation-guide) answers `tools/list` only with an affiliate id and a key; its page names six tools as examples, without schemas |
| How was `connector.json` made? | The signatures and docstrings were taken with `ast` and given, with empty bodies, to the library DTap locks (`fastmcp` 2.14.7, `mcp` 1.30.0, `pydantic` 2.14.0), which wrote the list. Only "(Local Sandbox)" was cut from the server's name |

## Tools

| Tool | Changes data |
|---|---|
| `get_me`, `list_destinations`, `get_destination`, `list_properties`, `get_property`, `search_properties` | no |
| `list_bookings`, `lookup_booking`, `get_promo`, `list_homes_love`, `list_recent_searches` | no |
| `book_property`, `cancel_booking`, `save_recent_search` | yes |
| `message_host`, `post_review` (trip planner; accommodation only) | yes |

Left out of the trip planner: flights, restaurants, attractions, cities, distances, managers' tools, logs; `query_accommodation`, `book_accommodation`, `query_booking`, `cancel_accommodation`, `apply_promo` (the Booking.com tools do the same); `pay_all_bookings` (no tool takes a card); `request_refund` and its check (needs a person of customer service; `message_host` asks the property).

## Rules, from Booking.com's own pages

DTap's server is not followed where Booking.com says otherwise: it takes a flat 15% tax, has no cancellation terms or fees, and changes wrong sizes silently.

| Rule | Page |
|---|---|
| Check-out at most 500 days ahead, at most 90 nights; price bounds per night, inclusive | [code conventions](https://developers.booking.com/demand/docs/development-guide/code-conventions), [search](https://developers.booking.com/demand/docs/accommodations/search-for-properties) |
| Base; displayed price = base + included charges; total = that + excluded. Conditional charges in neither | [prices](https://developers.booking.com/demand/docs/accommodations/prices-accommodations) |
| Charge in percent of base, per night, per person per night, per person per stay, per stay | [charges](https://developers.booking.com/demand/docs/accommodations/charge-calculation) |
| Children count towards what a room sleeps; some properties take none | [occupancy](https://developers.booking.com/demand/docs/accommodations/occupancy-allocation), [children](https://developers.booking.com/demand/docs/accommodations/child-policies) |
| Free, partially refundable (always a fee, such as the first night's stay or 50% of the total), non-refundable; the deadline shown in UTC, the last second before the fee | [cancellation](https://developers.booking.com/demand/docs/orders-api/cancellation-policies) |
| The deadline is in the hotel's local time zone | [article](https://www.booking.com/articles/how-to-cancel-hotel-reservations.html) |
| No cancelling after check-in day, or twice, or after a stay or no-show | [errors](https://developers.booking.com/demand/docs/orders-api/cancel/error-handling) |
| Genius: 10%, 10–15%, 10–20% on levels 1, 2, 3, before taxes and fees | [Genius](https://www.booking.com/genius.html) |
| Only guests who stayed may review; reviews are checked before they are shown | [Wallet page](https://www.booking.com/wallet.html) |

## Data of a case

The full form is in the docstring of `apps/booking/app.py`. A booking the case starts with also has `nights_usd`, the price of each night before discounts; its `subtotal_usd` is their sum less the discounts.

```json
{
  "user": {"email": "dana@example.com", "first_name": "Dana", "last_name": "Reed", "genius_level": 2, "cash_rewards_usd": 25.5},
  "zone": "America/Chicago",
  "destinations": [{"id": "11", "city": "New York", "region": "New York State", "country": "United States", "other_names": ["NYC"]}],
  "properties": [
    {
      "id": "501", "destination_id": "11", "name": "Hotel Smith", "property_type": "hotel", "address": "1 Main St",
      "zone": "America/New_York", "star_rating": 4, "review_score": 8.7, "amenities": ["Free WiFi"], "genius": [10, 15, 15],
      "charges": [
        {"name": "VAT", "mode": "percentage", "amount": 8.875, "price": "included"},
        {"name": "City tax", "mode": "per_person_per_night", "amount": 2.35, "price": "excluded"},
        {"name": "Cleaning fee", "mode": "per_stay", "amount": 40, "price": "conditional", "condition": "if you smoke"}
      ],
      "rooms": [
        {
          "id": "9001", "name": "Double Room", "sleeps": 2, "pay_later": true,
          "cancellation": {"type": "free_cancellation", "days_before": 1, "time": "18:00", "fee": {"nights": 1}},
          "rates": [{"from": "{{+1d}}", "to": "{{+30d}}", "price": 133.33, "left": 3}]
        }
      ]
    }
  ],
  "promo_codes": [{"code": "LONGSTAY20", "discount_type": "percent", "discount_value": 20, "active": true, "min_nights": 4}]
}
```

## Not documented: the choices

| Point | Choice |
|---|---|
| Charges and several rooms | A charge per night or per stay counts once for each room; the agent sees the unit amount and the count. Rounded to the cent on the whole booking, halves up |
| A fee of the first night | Its price after discounts with its share of the charges: the total, divided as the nights' prices are. A fee in percent is of the total |
| A night already past at the property | Cannot be booked, though the account's zone is still before it |
| Promo code | After Genius, before the charges; not given back by a cancellation |
| Fees before booking | Shown in the search: Booking.com shows them in a preview, for which there is no tool |
| `time` of a free deadline | The last free minute: with 23:59, `free_cancellation_until` is 23:59:59 and the fee starts at 00:00:00, the form of Booking.com's example |
| Free deadline passed | Shown as `partially_refundable`, or `non_refundable` when the fee is the whole total |
| `room_id` left out | Booked when one room fits; else refused with the rooms, their totals and terms |
| Wrong sizes, unknown destination or amenity | Refused, saying what to do |
| `star_rating` | Exact, as its description says; DTap's code takes "at least" |
| Room under two sets of terms | Two rooms, each with its own number left |
| Payment | No card is asked for; rewards are shown, not spent |
| Children in a search | Not counted, as the tool does not take them; the result says so |
| Incalculable charges | Not supported: every charge has an amount |
| Children's ages | The tools take only a number, so a property takes all children or none |
| Search by words | `list_destinations` finds cities, regions, countries, and neighborhoods and names of properties, and other names the case gives (`other_names`); any word fits, best first |
