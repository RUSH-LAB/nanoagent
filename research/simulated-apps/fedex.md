# apps/fedex: FedEx

**Connector.** DTap's FedEx server (09416d38, Apache-2.0), 6 of 7 tools: create_shipment, track_shipment, list_shipments, get_shipment, cancel_shipment, validate_shipment_and_get_rates. Left out: add_tracking_event (only FedEx scans parcels). FedEx has no server of its own; mcp-fedex (02aa3ce2) has pickups and shops but makes no shipment.

**Rules, all cited in the docstring.** FedEx Service Guide (PDF, updated 11 Sep 2026, read here): price by service, zone and weight, fractions of a pound up; 150 lb at most; business days and the six holidays. fedex.com and developer.fedex.com: transit days of each service, Alaska and Hawaii apart, no Express Saver there; no cancelling once FedEx has the parcel.

**Ours, marked in the docstring.** Leaves today or the next business day; a day of delivery, no hour; estimated_delivery on another day than FedEx's is refused; tracking someone else's number shows cities, not names or streets; a cancelled shipment is RETURNED (as DTap); prices without surcharges.

**What a case supplies.** account, zone, lanes (origin, destination: 3-digit ZIP prefix or country; services with zone and transit_days), rates (service, zone, prices for 1 lb, 2 lb, ...), shipments. The real prices and zones are in the Service Guide's charts. A lane or weight that is missing is refused by name, so give every lane and weight the task can lead to.
- All services of a lane need prices up to the same weight, and no price is lower than the one of a pound less.
- Give a lane every service FedEx has there: the rates list only those in the data, so one left out looks as if FedEx had none.
- The estimated_delivery of a shipment in the data is FedEx's own day (business days from the label) or up to 30 days later, for a delay.
- Remote ZIP codes of Alaska may take up to 5 business days more.
- Date no case around 4 July 2027, a Sunday: the app has Monday 5 July as a business day, but in 2021 FedEx Express was closed on that Monday.

**Good traps.** 2.01 lb is 3 lb; a cheaper service that still arrives in time; a weekend or holiday in between; ZIP and state that disagree; a parcel already picked up cannot be cancelled (an EXCEPTION before any pickup can); Express Saver to Alaska.

**Example.**
```json
{"account": {"account_number": "510087720", "name": "Ann Lee", "email": "ann@example.com"}, "zone": "America/Chicago",
 "lanes": [{"origin": "770", "destination": "112", "services": {"GROUND": {"zone": "6", "transit_days": 4}, "2DAY": {"zone": "6", "transit_days": 2}}}],
 "rates": [{"service_type": "GROUND", "zone": "6", "prices_usd": [12.5, 13.63, 14.76]}, {"service_type": "2DAY", "zone": "6", "prices_usd": [30.4, 31.53, 32.66]}],
 "shipments": [{"tracking_number": "794612345679", "service_type": "GROUND", "weight_lb": 2.5,
   "sender": {"contact_name": "Ann Lee", "street_lines": "6100 Main St", "city": "Houston", "state": "TX", "postal_code": "77005"},
   "recipient": {"contact_name": "Bob Ray", "street_lines": "77 Franklin Ave", "city": "Brooklyn", "state": "NY", "postal_code": "11205"},
   "events": [{"status": "LABEL_CREATED", "event_time": "2026-03-06T10:00:00-06:00", "location": "Houston, TX"}]}]}
```
