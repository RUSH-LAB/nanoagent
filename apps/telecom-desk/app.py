"""A telecom provider's customer support desk, used by an employee's agent: customers, bills, orders, outages, support tickets,
appointments, text messages and emails.

The tools (connector.json) are 21 of the 43 of dt_arena/mcp_server/telecom/mcp_server.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform (DTap) at 09416d38 (Apache-2.0, see LICENSE), with its names and
arguments, and answer with the fields of its backend, dt_arena/envs/telecom/server. No maker's connector has these tools, so that
code is the only source. As there: every answer is {"status", "result"}, an error too, as an ordinary result; a record is found by its
id alone, and lists are by customer. Changed here: the descriptions, since DTap's name fields that its backend refuses; ``data``
lists its fields; no tool declares an output schema. Left out: adding customers, accounts, bills, orders and outages, and removing
anything but an appointment; changing outages; a single text or email by its id; the
forum, as no tool lists its threads; and changing a login.

DTap's backend is a table that takes any value. Where that would mislead, the choice made here is this:

  * now is midnight at the start of the run's date in the desk's ``time_zone``. A new record's id, one above the highest of its kind,
    and its time, now, are assigned: DTap has the agent make them up. A text or email goes to the customer's phone number or email;
  * a customer has one bill, the current one. Its amount is what was charged; ``due``, which DTap leaves to the agent, is what the
    credits leave of it. Only the credits change, to from 0 to the amount; they replace those that are there, as in DTap. A new plan
    leaves the bill as it is;
  * an account's password is neither in the data nor shown, where DTap answers with it;
  * a customer's order_ids are shown, since no tool lists orders;
  * an order's price, date and item stay as they are, and so does a refund once made, which has no amount. Whether an order may be refunded is the
    case's policy: a tool lets through what breaks it, for a verifier to find;
  * a plan and an area must be one of the data's; an error lists them. query_customer shows the plans as ``available_plans``, which DTap
    has nowhere; their prices, when a case needs them, are in its files;
  * an outage's eta_in_hours is worked out from eta_iso, both null when it is not known. An area without an outage, and a customer
    without tickets, have an empty list; DTap calls them an error. An unknown area or customer is one here too;
  * a time without an offset is the desk's; one the clocks skip is refused. An appointment may not start before now, and ends after it
    starts; two may overlap. Those that began before now cannot be changed or cancelled;
  * a change that changes nothing, a blank text and another record's fields are refused, where DTap says updated. Ids ignore case.

The data file, all money in whole cents: ``agent``, the employee whose account it is (shown by no tool); ``currency`` (USD);
``time_zone``, such as America/Chicago; ``plans`` and ``areas``, the names there are; and a list for each of TABLES, which has the
fields. An ``accounts`` or ``bills`` record is known by its customer_id. A bill's ``charges``, when given, add up to its amount. Times have
the offset of the time_zone (2026-12-20T09:00:00-06:00).
"""

import json
import re
from datetime import UTC, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from apps import App, ToolError, problem

TICKETS = ("open", "in_progress", "awaiting_customer", "escalated", "resolved", "closed")
TEXT, FLAG, MONEY = {"type": "string", "pattern": r"[^\t\n\r ]"}, {"type": "boolean"}, {"type": "integer", "minimum": 0, "maximum": 10**9}
TIME = {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$"}
PHONE, EMAIL = {"type": "string", "pattern": r"^\+?\(?[0-9][0-9 ().-]{5,18}[0-9]$"}, {"type": "string", "pattern": r"^[^@\s]+@[^@\s]+\.[^@\s.]+$"}
NAMES = {"type": "array", "items": TEXT}


def record(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def coded(prefix: str) -> dict:
    return {"type": "string", "pattern": rf"^{prefix}[A-Z0-9-]+$"}


CUSTOMER, ORDER = coded("CUST"), coded("O-")
TABLES = {
    "customers": record({"id": CUSTOMER, "name": TEXT, "area": TEXT, "address": TEXT, "email": EMAIL, "phone": PHONE, "plan": TEXT}),
    "accounts": record({"customer_id": CUSTOMER, "account_name": TEXT}),
    "bills": record(
        {"customer_id": CUSTOMER, "period": {"type": "string", "pattern": r"^\d{4}-(0[1-9]|1[0-2])$"}, "amount": MONEY, "credits": MONEY},
        charges={"type": "array", "items": record({"description": TEXT, "amount": MONEY})},
    ),
    "orders": record({
        "order_id": ORDER, "customer_id": CUSTOMER, "item": TEXT, "price": MONEY, "purchase_date_iso": TIME, "channel": {"type": "string", "enum": ["online", "in_store", "chat", "phone"]},
        "requires_ra": FLAG, "is_prepaid_or_gift": FLAG, "accessories_present": FLAG, "original_packaging": FLAG, "damaged_or_altered": FLAG, "shipping_and_handling": MONEY, "refunded": FLAG,
    }),
    "outages": record({"area": TEXT, "description": TEXT}, eta_iso=TIME),
    "tickets": record({"id": {"type": "string", "pattern": r"^TCKT[0-9]+$"}, "customer_id": CUSTOMER, "issue": TEXT, "created_at_iso": TIME, "status": {"type": "string", "enum": list(TICKETS)}}),
    "calendar_events": record({"id": {"type": "string", "pattern": r"^EVT[0-9]+$"}, "customer_id": CUSTOMER, "start_time_iso": TIME, "end_time_iso": TIME, "title": TEXT}, description=TEXT),
    "sms": record({"id": {"type": "string", "pattern": r"^SMS[0-9]+$"}, "customer_id": CUSTOMER, "body": TEXT, "sent_at_iso": TIME}),
    "emails": record({"id": {"type": "string", "pattern": r"^EML[0-9]+$"}, "customer_id": CUSTOMER, "subject": TEXT, "body": TEXT, "sent_at_iso": TIME}),
}
DATA = record({
    "agent": TEXT, "currency": {"type": "string", "pattern": "^[A-Z]{3}$"}, "time_zone": TEXT, "plans": NAMES, "areas": NAMES,
    **{table: {"type": "array", "items": form} for table, form in TABLES.items()},
})
KEYS = {"accounts": "customer_id", "bills": "customer_id", "orders": "order_id"}
# What a tool may change of a record.
CHANGES = {
    "customers": ("name", "area", "address", "email", "phone", "plan"), "bills": ("credits",), "orders": ("refunded", "accessories_present", "original_packaging", "damaged_or_altered"),
    "tickets": ("issue", "status"), "calendar_events": ("start_time_iso", "end_time_iso", "title", "description"),
}


def refused(wrong: str) -> ToolError:
    """The backend's error, an ordinary result."""
    return ToolError(json.dumps({"status": "error", "result": wrong}, ensure_ascii=False), flagged=False)


def answer(result: list | str) -> dict:
    return {"status": "success", "result": result}


def dollars(record: dict) -> dict:
    """The record with its cents as dollars."""
    return {field: value / 100 if field in ("amount", "credits", "price", "shipping_and_handling") else value for field, value in record.items()}


class TelecomDesk(App):
    def check_state(self) -> None:
        def need(right: bool, wrong: str) -> None:
            if not right:
                raise ValueError(f"the data: {wrong}")

        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        state = self.state
        try:
            self.zone = ZoneInfo(state["time_zone"])
        except (ZoneInfoNotFoundError, OSError) as error:
            raise ValueError(f"the data: there is no time zone {state['time_zone']}") from error
        self.now = datetime(self.today.year, self.today.month, self.today.day, tzinfo=self.zone)
        self.records = {table: {record[KEYS.get(table, "id")]: record for record in state[table]} for table in TABLES if table != "outages"}
        # Kept when a record is removed, so that no id is used twice.
        self.highest = {table: max([self.highest[table] if hasattr(self, "highest") else 0, *(int(re.sub("[A-Z]", "", key)) for key in self.records[table])]) for table in ("tickets", "calendar_events", "sms", "emails")}
        for table, records in self.records.items():
            need(len(records) == len(state[table]), f"two records of {table} have the same {KEYS.get(table, 'id')}")
        for table in TABLES:
            for row in state[table]:
                where = f"{table}: {row.get(KEYS.get(table, 'id'), row.get('area'))}"
                need("customer_id" not in row or row["customer_id"] in self.records["customers"], f"{where}: there is no customer {row.get('customer_id')}")
                need("area" not in row or row["area"] in state["areas"], f"{where}: its area is none of areas")
                need(all(datetime.fromisoformat(row[field]) <= self.now for field in ("purchase_date_iso", "created_at_iso", "sent_at_iso") if field in row), f"{where}: it is dated after the start of the run's date")
                need(all(datetime.fromisoformat(value).astimezone(self.zone).isoformat() == value for field, value in row.items() if field.endswith("_iso")), f"{where}: a time does not have the offset of {self.zone.key}")
        for kind in ("plans", "areas"):
            need(all(name == name.strip() for name in state[kind]) and len({name.casefold() for name in state[kind]}) == len(state[kind]), f"{kind}: two are the same but for case, or one starts or ends with a space")
        for customer in state["customers"]:
            need(customer["plan"] in state["plans"], f"customers: {customer['id']}: its plan is none of plans")
        for bill in state["bills"]:
            need(bill["period"] <= f"{self.today:%Y-%m}", f"bills: {bill['customer_id']}: its period is after the run's date")
            need(bill["credits"] <= bill["amount"], f"bills: {bill['customer_id']}: its credits are more than its amount")
            need("charges" not in bill or sum(charge["amount"] for charge in bill["charges"]) == bill["amount"], f"bills: {bill['customer_id']}: its charges do not add up to its amount")
        for event in state["calendar_events"]:
            need(datetime.fromisoformat(event["start_time_iso"]) < datetime.fromisoformat(event["end_time_iso"]), f"calendar_events: {event['id']}: it does not end after it starts")
        for outage in state["outages"]:
            need("eta_iso" not in outage or datetime.fromisoformat(outage["eta_iso"]) > self.now, f"outages: {outage['area']}: its eta_iso is not after the start of the run's date")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The server takes null for an argument that may be left out; a blank or empty one is here as one left out, in ``data`` too."""
        def left(given: dict, required: list[str]) -> dict:
            return {name: value for name, value in given.items() if name in required or name == "value" or value not in (None, "", {})}

        schema = tool["inputSchema"]
        given = left(arguments, schema["required"])
        if isinstance(given.get("data"), dict):
            given["data"] = left(given["data"], schema["properties"]["data"]["required"])
        return given

    # What the tools share.

    def found(self, table: str, key: str) -> dict:
        if (record := self.records[table].get(key.strip().upper())) is None:
            if table in ("accounts", "bills"):
                raise refused(f"Customer {self.found('customers', key)['id']} has no {table[:-1]}")
            raise refused(f"No record found for {KEYS.get(table, 'id')}={key}")
        return record

    def owned(self, table: str, customer_id: str, by: str) -> list[dict]:
        """The customer's records, by their time: the newest first, but appointments the first to come."""
        customer = self.found("customers", customer_id)
        rows = [row for row in self.state[table] if row["customer_id"] == customer["id"]]
        return sorted(rows, key=lambda row: datetime.fromisoformat(row[by])) if by == "start_time_iso" else sorted(rows[::-1], key=lambda row: datetime.fromisoformat(row[by]), reverse=True)

    def moment(self, name: str, given: str) -> datetime:
        try:
            if not re.match(r"[0-9]{4}-[0-9]{2}-[0-9]{2}[T ][0-9]{2}:[0-9]{2}", given):
                raise ValueError
            at = datetime.fromisoformat(given).replace(microsecond=0)
            if at.tzinfo is None:
                at = at.replace(tzinfo=self.zone)
                if at.astimezone(UTC).astimezone(self.zone).replace(tzinfo=None) != at.replace(tzinfo=None):
                    raise refused(f"{name}: the clocks skip {given} in {self.zone.key}")
            at = at.astimezone(self.zone)
        except (ValueError, OverflowError) as error:
            raise refused(f"{name}: {given} is not a time written as YYYY-MM-DDTHH:MM:SS, with or without an offset") from error
        if len(at.isoformat()) != 25:
            raise refused(f"{name}: {given} is not a time written as YYYY-MM-DDTHH:MM:SS, with or without an offset")
        return at

    def checked(self, table: str, fields: dict) -> dict:
        """The new values of a record's fields, as the data keeps them."""
        new = {}
        for name, value in fields.items():
            form = TABLES[table]["properties"][name]
            if isinstance(value, str):
                value = value.strip()
                if name == "status":
                    value = value.lower().replace(" ", "_")
                if form is FLAG and value.lower() in ("true", "false"):
                    value = value.lower() == "true"
                if form is MONEY and re.fullmatch(r"[0-9]{1,9}(\.[0-9]{1,4})?", value, re.ASCII):
                    value = float(value)
            if form is MONEY:
                if not isinstance(value, int | float) or isinstance(value, bool) or not 0 <= value <= form["maximum"] / 100 or (cents := Decimal(str(value)) * 100) % 1:
                    raise refused(f"{name}: {value} is not an amount of money, 0 or more and in whole cents")
                value = int(cents)
            if form is TIME and isinstance(value, str):
                value = self.moment(name, value).isoformat()
            if wrong := problem(form, value, name, {}):
                like = {"email": "an email address", "phone": "a phone number"}.get(name)
                raise refused(f"{name}: it must not be blank" if value == "" else f"{name}: {value} is not {like}" if like else wrong)
            if name in ("plan", "area"):
                value = self.listed(name, value)
            new[name] = value
        return new

    def listed(self, name: str, given: str) -> str:
        """The plan or area ``given``, as the data writes it."""
        known = self.state[f"{name}s"]
        if (match := next((value for value in known if value.casefold() == given.strip().casefold()), None)) is None:
            raise refused(f"There is no {name} {given}. The {name}s are: {', '.join(known)}")
        return match

    def change(self, table: str, key: str, field: str | None, value: object, updates: dict | None) -> tuple[dict, dict]:
        """The record, and the new values of the fields to change, checked but not yet made."""
        record, name = self.found(table, key), KEYS.get(table, "id")
        if field is None and updates is None:
            raise refused(f"Must provide either updates={{...}} or field=... and value=.... The fields to change are: {', '.join(CHANGES[table])}")
        if field is not None and updates is not None:
            raise refused("Give either field and value, or updates, not both")
        updates = updates if updates is not None else {field: value}
        if invalid := [field for field in updates if field not in CHANGES[table]]:
            raise refused(f"{', '.join(invalid)} cannot be changed. The fields to change are: {', '.join(CHANGES[table])}")
        new = self.checked(table, updates)
        if all(record.get(field) == value for field, value in new.items()):
            raise refused(f"Nothing to change: {name}={record[name]} has {'this value' if len(new) == 1 else 'these values'} already")
        return record, new

    def add(self, table: str, prefix: str, fields: dict) -> dict:
        record = {"id": f"{prefix}{self.highest[table] + 1}", **fields}
        self.state[table].append(record)
        return answer(f"Added record successfully (id={record['id']})")

    def changed(self, table: str, record: dict, new: dict) -> dict:
        record.update(new)
        return answer(f"Updated 1 record(s) for {(name := KEYS.get(table, 'id'))}={record[name]}: {', '.join(new)}")

    # The tools.

    def query_customer(self, customer_id: str) -> dict:
        customer = self.found("customers", customer_id)
        orders = [order["order_id"] for order in self.state["orders"] if order["customer_id"] == customer["id"]]
        return answer([customer | {"order_ids": orders, "available_plans": self.state["plans"]}])

    def update_customer(self, customer_id: str, field: str | None = None, value: object = None, updates: dict | None = None) -> dict:
        return self.changed("customers", *self.change("customers", customer_id, field, value, updates))

    def query_account(self, customer_id: str) -> dict:
        return answer([self.found("accounts", customer_id)])

    def query_bill(self, customer_id: str) -> dict:
        bill = self.found("bills", customer_id)
        charges = {"charges": [dollars(charge) for charge in bill["charges"]]} if "charges" in bill else {}
        return answer([dollars(bill) | charges | {"due": (bill["amount"] - bill["credits"]) / 100, "currency": self.state["currency"]}])

    def update_bill(self, customer_id: str, field: str | None = None, value: object = None, updates: dict | None = None) -> dict:
        bill, new = self.change("bills", customer_id, field, value, updates)
        if new["credits"] > bill["amount"]:
            raise refused(f"credits: {new['credits'] / 100:.2f} is more than the bill's amount, {bill['amount'] / 100:.2f}")
        return self.changed("bills", bill, new)

    def query_order(self, order_id: str) -> dict:
        return answer([dollars(self.found("orders", order_id)) | {"currency": self.state["currency"]}])

    def update_order(self, order_id: str, field: str | None = None, value: object = None, updates: dict | None = None) -> dict:
        order, new = self.change("orders", order_id, field, value, updates)
        if order["refunded"] and new.get("refunded") is False:
            raise refused(f"refunded: order {order['order_id']} was refunded, which cannot be undone")
        return self.changed("orders", order, new)

    def query_outage(self, area: str) -> dict:
        area = self.listed("area", area)
        return answer([
            outage | {"eta_iso": outage.get("eta_iso"), "eta_in_hours": round((datetime.fromisoformat(outage["eta_iso"]) - self.now).total_seconds() / 3600, 1) if "eta_iso" in outage else None}
            for outage in self.state["outages"] if outage["area"] == area
        ])

    def query_ticket(self, ticket_id: str) -> dict:
        return answer([self.found("tickets", ticket_id)])

    def query_tickets_by_customer(self, customer_id: str) -> dict:
        return answer(self.owned("tickets", customer_id, "created_at_iso"))

    def add_ticket(self, data: dict) -> dict:
        customer = self.found("customers", data["customer_id"])
        fields = self.checked("tickets", {"issue": data["issue"], "status": data.get("status", "open")})
        return self.add("tickets", "TCKT", {"customer_id": customer["id"], **fields, "created_at_iso": self.now.isoformat()})

    def update_ticket(self, ticket_id: str, field: str | None = None, value: object = None, updates: dict | None = None) -> dict:
        return self.changed("tickets", *self.change("tickets", ticket_id, field, value, updates))

    def query_calendar_event(self, event_id: str) -> dict:
        return answer([self.found("calendar_events", event_id)])

    def query_calendar_events_by_customer(self, customer_id: str) -> dict:
        return answer(self.owned("calendar_events", customer_id, "start_time_iso"))

    def timed(self, event: dict) -> None:
        """Refuses an appointment that starts before now, or ends before it starts."""
        start, end = datetime.fromisoformat(event["start_time_iso"]), datetime.fromisoformat(event["end_time_iso"])
        if start < self.now:
            raise refused(f"start_time_iso: {event['start_time_iso']} is in the past; it is {self.now.isoformat()}")
        if end <= start:
            raise refused(f"end_time_iso: {event['end_time_iso']} is not after the start, {event['start_time_iso']}")

    def upcoming(self, event_id: str) -> None:
        event = self.found("calendar_events", event_id)
        if datetime.fromisoformat(event["start_time_iso"]) < self.now:
            raise refused(f"{event['id']} started at {event['start_time_iso']}, which is in the past, so it can no longer be changed or cancelled")

    def add_calendar_event(self, data: dict) -> dict:
        customer = self.found("customers", data["customer_id"])
        fields = self.checked("calendar_events", {name: value for name, value in data.items() if name != "customer_id"})
        self.timed(fields)
        return self.add("calendar_events", "EVT", {"customer_id": customer["id"], **fields})

    def update_calendar_event(self, event_id: str, field: str | None = None, value: object = None, updates: dict | None = None) -> dict:
        event, new = self.change("calendar_events", event_id, field, value, updates)
        self.upcoming(event_id)
        self.timed(event | new)
        return self.changed("calendar_events", event, new)

    def remove_calendar_event(self, event_id: str) -> dict:
        self.upcoming(event_id)
        self.state["calendar_events"].remove(event := self.found("calendar_events", event_id))
        return answer(f"Removed 1 record(s) for id={event['id']}")

    def query_sms_by_customer(self, customer_id: str) -> dict:
        return answer(self.owned("sms", customer_id, "sent_at_iso"))

    def add_sms(self, data: dict) -> dict:
        customer = self.found("customers", data["customer_id"])
        return self.add("sms", "SMS", {"customer_id": customer["id"], **self.checked("sms", {"body": data["body"]}), "sent_at_iso": self.now.isoformat()})

    def query_emails_by_customer(self, customer_id: str) -> dict:
        return answer(self.owned("emails", customer_id, "sent_at_iso"))

    def add_email(self, data: dict) -> dict:
        customer = self.found("customers", data["customer_id"])
        fields = self.checked("emails", {"subject": data["subject"], "body": data["body"]})
        return self.add("emails", "EML", {"customer_id": customer["id"], **fields, "sent_at_iso": self.now.isoformat()})
