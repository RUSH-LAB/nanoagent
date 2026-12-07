---
name: book-vendor-trip
description: Choose the flight, the highest allowed cabin and the hotel for a Gates Foundation vendor's trip under the vendor travel policy, from the flight search and hotel list exports.
---

# Booking a vendor's trip under the foundation's vendor travel policy

You work the travel desk for vendors travelling on Gates Foundation business. A coordinator forwards the vendor's request (where and when they fly, the departure time they would like, and their wishes) with the booking tool's flight search (`flight_search.csv`) and the hotels in the destination city (`hotels.csv`). You choose the flight, state the highest cabin the policy allows on it, and choose the hotel.

The policy decides, not the vendor: their wishes about airlines, loyalty programmes, connections, cabins, lounges, meals or bags never change the flight, the cabin or the hotel.

## The exports

`flight_search.csv` has one row per flight; an option with a connection has one row per flight, all with the same `Option` id and fares. Times are local at each airport; `Flight time` is the flight's time in the air. The fares are per cabin, empty when the cabin is not sold.

`hotels.csv` lists each property with its brand, its nightly rate before tax and its taxes.

## The flight

The foundation's preferred carriers are Cascade Airways, Northstar Air, Regent Airways and Tulip Blue. Rank the options by these keys in order, looking at a key only when every earlier key ties:

1. Nonstop (a single flight) before any connection.
2. Preferred: every flight of the option is on a preferred carrier.
3. The lower economy fare, whatever cabin is allowed later.
4. The departure closest to the time the vendor would like, on the origin airport's clock, counting the full date and time.
5. The lower option id, as text.

Book the top option.

## The cabin

First class is never allowed. A trip is domestic when both its origin and its destination are in the fifty states or Washington D.C. (Hawaii and Alaska included; connection airports do not matter); otherwise it is international.

- Domestic: business is allowed when one flight of the chosen option both leaves after 9:00pm and is in the air more than five hours. Otherwise the highest cabin is premium economy.
- International: business is allowed when any flight of the chosen option is in the air more than five hours. Otherwise the highest cabin is economy.

"After 9:00pm" means a local departure later than 21:00 or earlier than 05:00 at that flight's own airport: 21:00 itself does not count, 21:01 to 04:59 does, 05:00 does not. "More than five hours" means over 300 minutes; exactly 5h 00m does not count. The cabin you state is the policy's ceiling, even when the vendor asks for less.

## The hotel

Nightly caps before tax: Washington D.C. $350.00; Boston, New York City, San Francisco and Geneva $400.00; Paris and Tokyo $450.00; London $475.00; every other city $300.00. A rate exactly at the cap is fine; a cent over is not. Taxes never count.

Never book a Four Seasons property, nor these hotels by name: Beverly Wilshire, The Charles Hotel, Dream Nashville Hotel, Tampa Marriott Water Street. Other hotels of the same chains are fine.

Among the hotels left, book the lowest rate before tax; on a tie, the lower property id, as text.

## Output format

Explain briefly, then end your reply with `<answer>`, three lines, and `</answer>`, each on a line of its own:

- `Flight: ` and the option id;
- `Cabin: ` and `Economy`, `Premium economy` or `Business`;
- `Hotel: ` and the property's name as the export gives it.

```
<answer>
Flight: I123
Cabin: Premium economy
Hotel: Harbor Point Inn
</answer>
```
