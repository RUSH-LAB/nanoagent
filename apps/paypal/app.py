"""A small seller's PayPal account, through the tools of PayPal's own agent toolkit.

The tools (connector.json, 25 of its 48) are those of the MCP server in https://github.com/paypal/agent-toolkit at a3aa9639,
typescript/ 1.11.0 (Apache-2.0, see LICENSE): names, descriptions and arguments copied from src/shared, the arguments in the
JSON Schema its MCP SDK makes of them. Changed there: start_date and end_date of list_transactions declare no default, for
it is the moment the tools are listed. What the tools return is what PayPal's API answers, as the toolkit passes it on: ""
where that has no body, and a failure as an ordinary result, {"ok": false, "status", "code", "message"}; the message is not
cut at 200 characters as there, and may end with what to do instead. Of the API's links only those to follow are given.
Left out: recurring series (so a search finds none), reminders by schedule, conditional rules, QR codes, the next invoice
number, updating an invoice, recording a refund, creating products, plans and subscriptions, updating them, and insights.

What PayPal does follows its own API descriptions, https://github.com/paypal/paypal-rest-api-specifications at 1d6f9b9e
(Apache-2.0), openapi/, and its pages, read on 2026-12-25:

  * invoicing_v2: sending a draft whose date is in the future schedules it, any other is sent at once, and sending again has
    no effect; one with send_to_recipient false is shared by its link. PayPal replaces the subject and note of a notification
    by its own. At most 2 reminders a day, for a SENT, UNPAID or PARTIALLY_PAID invoice. Only a sent invoice without payments
    can be cancelled, only a draft or scheduled one deleted, and then its number is free again. A payment recorded cannot
    exceed the amount due, and is all of it when no amount is given. Tax is on the price after discount. The invoicer's email
    must be the account's. The next number adds one to the last. The lengths and ranges of the fields;
  * checkout_orders_v2 and developer.paypal.com/api/rest/reference/orders/v2/errors: an order made with a return URL, as the
    toolkit always does, needs the payer's action, and is captured once, after the payer has approved it. The tax of an order
    must be that of one unit, rounded, times the quantity;
  * payments_payment_v2 and developer.paypal.com/checkout/refund-payment: a refund is in the payment's currency, at most what
    is not yet refunded, which it is when no amount is given, within 180 days of the payment, and cannot be cancelled. While
    a dispute is open, no partial refund. paypal.com/us/cshelp/article/how-do-i-issue-a-refund-help101: a refund costs no
    fee, and the fees of the payment are not returned;
  * customer_disputes_v1: accepting a claim closes the dispute in the customer's favor and refunds the disputed amount;
  * reporting_transactions_v1: at most 31 days at once, the last 3 years; S successful, P pending, D denied, V fully refunded.
    developer.paypal.com/docs/transaction-search/transaction-event-codes: T0006 is a checkout payment, T0007 one of an
    invoice or button, T0002 of a subscription, T1107 a refund. Who paid is not in the list, since the toolkit does not ask;
  * shipping_shipment_tracking_v1: the statuses; a tracking number needs its carrier, by PayPal's code;
  * billing_subscriptions_v1: only an ACTIVE or SUSPENDED subscription can be cancelled, with a reason of 128 characters;
  * developer.paypal.com/api/rest/reference/currency-codes: the currencies, of which HUF, JPY and TWD have no decimals.

Where PayPal documents nothing, or its descriptions disagree, the choice made here is this:

  * every time is in UTC, and "now" is midnight at the start of the run's date;
  * an invoice paid by what the seller records is PAID, as the tool and the API's call say, not MARKED_AS_PAID; one sent by
    its link, or to a recipient without an email address, is SHARED; UNPAID never occurs, an unpaid invoice being SENT, and a
    search for only such statuses is refused with those there are. It has one recipient, though the tool speaks of several,
    a total above zero, and no due date when made here, since the tool takes none. A number may not be used twice; the first
    is 0001. Each line is rounded to the cent, half up. PAY_BY_BANK is not offered;
  * recording a PAYPAL payment ties the invoice to a payment received, which has to be of the same amount and not
    refunded, even in part; refunding it later makes the invoice REFUNDED or PARTIALLY_REFUNDED, and nothing becomes due
    again. A payment may be dated before its invoice, as a deposit is;
  * searching an invoice by names, email, number or reference finds a part, whatever its case, accents and punctuation; dates
    and amounts include both ends, and a range with one end is refused, where the toolkit drops it in silence;
    a payment's time is the start of its day. Invoices, plans and disputes are listed newest first, transactions oldest
    first. Disputes are listed however old, and their pages work, which PayPal's API numbers not;
  * an order's itemTotal must be its cost times quantity, with or without tax, and its notes are refused, for the toolkit
    drops them. Capturing takes the fee the data gives;
  * any payment received can be refunded by its transaction ID, whatever the balance, which no tool shows. A refund of all that
    is left closes an open dispute in the customer's favor. A claim can be accepted while the dispute is OPEN or waits for the
    seller, there is no dispute fee, and the amounts held for disputes are not shown;
  * a range over 31 days is refused, where the toolkit moves its start in silence, and one end alone asks for the 31 days beside
    it. A search by ID ignores the status, whose default would hide a refunded payment;
  * a second shipment with the same number, an order that is not the transaction's, and carriers not in CARRIERS are refused;
  * an empty note_to_payer or new_tracking_number is one not given;
  * a cancelled subscription has no next billing; its cycles are not shown.

The data file. Money is a whole number of the currency's smallest unit (cents, yen), below zero only in transactions; times are
as 2026-02-02T10:14:09Z, none after now; percentages and invoice quantities are texts ("8.25"). ``user`` {name, email,
merchant_id}, and maybe these lists, as DATA names their fields:

  * ``transactions``: all the money in and out, each ``id`` of 17 letters and digits. ``amount`` is above zero for money received,
    ``fee`` is above zero and lost, ``status`` S, P or D, V being worked out. ``reference_id`` is the order (ODR), subscription
    (SUB) or transaction (TXN) it belongs to, which must be here. A refund made is a T1107 below zero whose TXN is the payment.
  * ``orders``: prices and taxes are for one unit. An APPROVED one has ``fee``, what capturing will cost; a COMPLETED one has
    ``capture_id``, a transaction of its total and with its reference.
  * ``invoices``: ``primary_recipients`` and ``invoicer`` as the API has them. ``payments`` are those recorded, {payment_id, method,
    date, amount}; a PAYPAL one's payment_id is its transaction, of the same amount and day, no other invoice's. ``status`` must be
    what the payments and refunds make it. ``notices`` are the emails sent: a verifier finds there the note and subject given.
  * ``disputes``: of a payment received; a resolved one has ``outcome``, and one RESOLVED_BUYER_FAVOUR ``refund_id``, of a
    refund of its amount or more, made while it was open.
  * ``shipments`` of payments received, ``plans`` with their price in ``cycles``, and ``subscriptions``, whose payments are the T0002s:
    each is a cycle's price, with tax, times the quantity, and may have the setup fee added, or be only that. One APPROVED may
    start after now.
"""

import json
import re
import unicodedata
from collections import Counter
from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from fractions import Fraction
from itertools import count
from pathlib import Path
from typing import Any

from apps import App, ToolError, problem

WHOLE = {"HUF", "JPY", "TWD"}  # currencies without decimals
CURRENCIES = ["AUD", "BRL", "CAD", "CHF", "CNY", "CZK", "DKK", "EUR", "GBP", "HKD", "HUF", "ILS", "JPY", "MXN", "MYR", "NOK", "NZD", "PHP", "PLN", "RUB", "SEK", "SGD", "THB", "TWD", "USD"]
# Of the 810 carriers PayPal knows, those a small seller meets.
CARRIERS = [
    *("UPS", "USPS", "FEDEX", "DHL", "UPS_FREIGHT", "UPS_MAIL_INNOVATIONS", "US_ONTRAC", "US_LASERSHIP", "AMAZON", "CA_CANADA_POST", "CA_PUROLATOR", "ROYAL_MAIL", "DHL_UK", "FEDEX_UK", "UK_DPD"),
    *("UK_YODEL", "MYHERMES", "DE_DHL_EXPRESS", "HERMES_DE", "DE_GLS", "DPD", "DPD_FR", "CHRONOPOST_FR", "FR_GLS", "LA_POSTE_SUIVI", "IT_POSTE_ITALIA", "GLS_ITALY", "DHL_ES", "DHL_PARCEL_NL"),
    *("POSTEN_NORGE", "DHL_AU", "DHL_JP", "SF_EX", "CN_CHINA_POST_EMS"),
]
SHIPPED = [
    *("CANCELLED", "DELIVERED", "LOCAL_PICKUP", "ON_HOLD", "SHIPPED", "SHIPMENT_CREATED", "DROPPED_OFF", "IN_TRANSIT", "RETURNED", "LABEL_PRINTED", "ERROR", "UNCONFIRMED", "PICKUP_FAILED"),
    *("DELIVERY_DELAYED", "DELIVERY_SCHEDULED", "DELIVERY_FAILED", "INRETURN", "IN_PROCESS", "NEW", "VOID", "PROCESSED", "NOT_SHIPPED", "COMPLETED"),
]
# What a dispute's status is for the seller.
DISPUTE_STATES = {
    "OPEN": "OPEN_INQUIRIES", "WAITING_FOR_SELLER_RESPONSE": "REQUIRED_ACTION", "WAITING_FOR_BUYER_RESPONSE": "REQUIRED_OTHER_PARTY_ACTION", "UNDER_REVIEW": "UNDER_PAYPAL_REVIEW",
    "RESOLVED": "RESOLVED",
}
REASONS = [
    *("MERCHANDISE_OR_SERVICE_NOT_RECEIVED", "MERCHANDISE_OR_SERVICE_NOT_AS_DESCRIBED", "UNAUTHORISED", "CREDIT_NOT_PROCESSED", "DUPLICATE_TRANSACTION", "INCORRECT_AMOUNT"),
    *("PAYMENT_BY_OTHER_MEANS", "CANCELED_RECURRING_BILLING", "PROBLEM_WITH_REMITTANCE", "OTHER"),
]
METHODS = ["BANK_TRANSFER", "CASH", "CHECK", "CREDIT_CARD", "DEBIT_CARD", "PAYPAL", "WIRE_TRANSFER", "OTHER"]
MOST = 10**12  # of any amount, in its smallest units
UNIT_MOST = 1_000_000  # of an invoice item's price and quantity
REFUND_DAYS, RANGE_DAYS, REMINDERS_A_DAY = 180, 31, 2
# The most characters of a field of an invoice, whichever party it is about.
LENGTHS = {
    **dict.fromkeys(("given_name", "surname"), 140), **dict.fromkeys(("business_name", "address_line_1", "address_line_2", "admin_area_1"), 300), "admin_area_2": 120, "postal_code": 60,
    "email_address": 254, "tax_id": 100, "tax_note": 40, "description": 1000, "quantity": 14, "invoice_number": 25, "reference": 120, "note": 4000, "additional_info": 40, "name": 200,
}
UNPROCESSABLE = "The requested action could not be performed, semantically incorrect, or failed business validation."
SAID = {400: "Request is not well-formed, syntactically incorrect, or violates schema.", 404: "The specified resource does not exist.", 422: UNPROCESSABLE}
EMAIL = r"[\w.!#$%&'*+/=?^`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+"
DECIMAL = r"-?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)"

TOOLS = {tool["name"]: tool["inputSchema"]["properties"] for tool in json.loads(Path(__file__).with_name("connector.json").read_text(encoding="utf-8"))["tools"]}
TEXT, FLAG = {"type": "string"}, {"type": "boolean"}
FILLED = TEXT | {"pattern": "[^ ]"}
CENTS = {"type": "integer", "minimum": 0, "maximum": MOST}
PAID, COUNT = CENTS | {"minimum": 1}, {"type": "integer", "minimum": 1, "maximum": 999}
DAY = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
TIME = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
TRANSACTION = TEXT | {"pattern": "^[A-Z0-9]{17}$"}
CURRENCY = {"type": "string", "enum": CURRENCIES}
ORDER_ADDRESS = TOOLS["create_order"]["shippingAddress"]["anyOf"][0]
PARTY = TOOLS["create_invoice"]["primary_recipients"]["items"]["properties"]["billing_info"]["properties"]


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


INVOICE_ITEMS = rows(
    {"name": FILLED, "quantity": TEXT, "unit_amount": CENTS | {"minimum": -MOST}},
    {"description": TEXT, "tax": shape({"name": TEXT, "percent": TEXT}, {"tax_note": TEXT}), "discount": shape({}, {"percent": TEXT, "amount": CENTS}), "item_date": DAY,
     "unit_of_measure": one("QUANTITY", "HOURS", "AMOUNT")},
)
LISTS = {
    "transactions": rows(
        {"id": TRANSACTION, "time": TIME, "event_code": TEXT | {"pattern": "^T[0-9]{4}$"}, "amount": CENTS | {"minimum": -MOST}, "currency_code": CURRENCY, "status": one("S", "P", "D")},
        {"fee": CENTS, "reference_id": TEXT, "reference_type": one("ODR", "TXN", "SUB"), "payer_id": TEXT, **dict.fromkeys(("subject", "note", "invoice_id", "custom_field"), TEXT)},
    ),
    "orders": rows(
        {"id": TRANSACTION, "create_time": TIME, "status": one("CREATED", "PAYER_ACTION_REQUIRED", "APPROVED", "COMPLETED"), "currency_code": CURRENCY,
         "items": rows({"name": FILLED, "quantity": COUNT | {"maximum": 10**10 - 1}, "unit_amount": CENTS}, {"tax": CENTS, "description": TEXT}) | {"minItems": 1}},
        {"shipping_cost": CENTS, "discount": CENTS, "shipping_address": ORDER_ADDRESS, "payer": shape({"name": FILLED, "email_address": TEXT}, {}), "fee": CENTS, "capture_id": TEXT},
    ),
    "invoices": rows(
        {"id": TEXT | {"pattern": "^INV2(-[A-Z0-9]{4}){4}$"}, "invoice_number": FILLED, "status": one("DRAFT", "SCHEDULED", "SENT", "SHARED", "PARTIALLY_PAID", "PAID", "PARTIALLY_REFUNDED",
                                                                                                             "REFUNDED", "CANCELLED"),
         "currency_code": CURRENCY, "invoice_date": DAY, "primary_recipients": TOOLS["create_invoice"]["primary_recipients"] | {"minItems": 1, "maxItems": 1},
         "items": INVOICE_ITEMS | {"minItems": 1, "maxItems": 100}, "create_time": TIME},
        {"due_date": DAY, "reference": TEXT, "note": TEXT, "invoicer": shape({}, {key: PARTY[key] for key in ("business_name", "name", "address", "email_address")} | {"tax_id": TEXT}),
         "shipping_cost": CENTS, "allow_tip": FLAG, "theme_color": TEXT, "allow_partial_payment": FLAG, "minimum_partial_payment": PAID, "sent_time": TIME, "cancel_time": TIME,
         "payments": rows({"payment_id": FILLED, "method": one(*METHODS), "date": DAY, "amount": PAID}, {"note": TEXT, "shipping_info": TOOLS["record_payment_for_invoice"]["shipping_info"]}),
         "notices": rows({"type": one("SEND", "REMIND", "CANCEL"), "time": TIME, "send_to_recipient": FLAG},
                         {"subject": TEXT, "note": TEXT, "additional_recipients": {"type": "array", "items": TEXT}})},
    ),
    "disputes": rows(
        {"id": TEXT | {"pattern": "^PP-[A-Z0-9-]+$"}, "transaction_id": TEXT, "create_time": TIME, "update_time": TIME, "amount": PAID, "reason": one(*REASONS), "status": one(*DISPUTE_STATES),
         "life_cycle_stage": one("INQUIRY", "CHARGEBACK", "PRE_ARBITRATION", "ARBITRATION")},
        {"channel": one("INTERNAL", "EXTERNAL", "ALERT"), "buyer_name": FILLED, "buyer_response_due": TIME, "seller_response_due": TIME,
         "outcome": one("RESOLVED_BUYER_FAVOUR", "RESOLVED_SELLER_FAVOUR", "RESOLVED_WITH_PAYOUT", "CANCELED_BY_BUYER"),
         "refund_id": TEXT, "accept_note": TEXT, "messages": rows({"posted_by": one("BUYER", "SELLER", "ARBITER"), "time": TIME, "content": TEXT}, {})},
    ),
    "shipments": rows({"transaction_id": TEXT, "tracking_number": FILLED, "carrier": one(*CARRIERS), "status": one(*SHIPPED), "update_time": TIME}, {}),
    "plans": rows(
        {"id": TEXT | {"pattern": "^P-[A-Z0-9]{10,30}$"}, "product_id": FILLED, "name": FILLED, "status": one("CREATED", "INACTIVE", "ACTIVE"), "currency_code": CURRENCY, "create_time": TIME,
         "cycles": rows({"tenure_type": one("TRIAL", "REGULAR"), "interval_unit": one("DAY", "WEEK", "MONTH", "YEAR"), "interval_count": COUNT, "price": CENTS},
                        {"total_cycles": COUNT}) | {"minItems": 1, "maxItems": 3}},
        {"description": TEXT, "setup_fee": CENTS, "tax": shape({"percent": TEXT, "inclusive": FLAG}, {})},
    ),
    "subscriptions": rows(
        {"id": TEXT | {"pattern": "^I-[A-Z0-9]{10,30}$"}, "plan_id": TEXT, "status": one("APPROVAL_PENDING", "APPROVED", "ACTIVE", "SUSPENDED", "CANCELLED", "EXPIRED"), "create_time": TIME,
         "start_time": TIME, "status_time": TIME, "subscriber": shape({"given_name": FILLED, "email_address": TEXT}, {"surname": TEXT})},
        {"quantity": COUNT, "status_change_note": TEXT, "next_billing": TIME, "outstanding_balance": CENTS, "failed_payments": COUNT | {"minimum": 0}},
    ),
}
DATA = shape({"user": shape({"name": FILLED, "email": TEXT, "merchant_id": TEXT | {"pattern": "^[A-Z0-9]{13}$"}}, {})}, LISTS)
AHEAD = {"buyer_response_due", "seller_response_due", "next_billing", "start_time"}  # times that may lie after now


def fail(status: int, text: str) -> ToolError:
    """A refusal by PayPal's API, as the toolkit gives it."""
    return ToolError(json.dumps({"ok": False, "status": status, "code": "PAYPAL_API_HTTP_ERROR", "message": f"{SAID[status]}: {text}"}, ensure_ascii=False), flagged=False)


def stopped(text: str) -> ToolError:
    """A refusal by the toolkit itself."""
    return ToolError(json.dumps({"error": {"message": text, "type": "paypal_error"}}, ensure_ascii=False), flagged=False)


def value(units: int, currency: str) -> str:
    return str(units) if currency in WHOLE else f"{'-' if units < 0 else ''}{abs(units) // 100}.{abs(units) % 100:02}"


def money(units: int, currency: str) -> dict:
    return {"currency_code": currency, "value": value(units, currency)}


def in_units(given: dict, currency: str, what: str) -> int:
    """The smallest units in an amount as the tools take it, {currency_code, value}."""
    text = given["value"]
    if given["currency_code"] != currency:
        raise fail(400, f"{what}: the currency must be {currency}, not {given['currency_code']}")
    if len(text) > 32 or not re.fullmatch(DECIMAL, text):
        raise fail(400, f"{what}: Amount value is invalid. Should be a numeric value, such as 25.00")
    if currency in WHOLE and "." in text:
        raise fail(400, f"{what}: {currency} does not support decimals")
    units = Fraction(text) * (1 if currency in WHOLE else 100)
    if units.denominator != 1:
        raise fail(400, f"{what}: only two decimal place precision is supported")
    if abs(units) > MOST:
        raise fail(400, f"{what}: the amount is too large")
    return int(units)


def in_cents(amount: float, what: str) -> Fraction:
    """The cents, maybe not whole, in a number of dollars."""
    if not 0 <= amount <= MOST // 100:
        raise fail(400, f"{what}: must be 0 or more, and at most {MOST // 100}")
    return Fraction(repr(amount)) * 100


def rounded(amount: Fraction) -> int:
    return int(abs(amount) + Fraction(1, 2)) * (-1 if amount < 0 else 1)


def percent(text: str) -> Fraction | None:
    """The part of one it is, or None when it is not from 0 to 100 with at most 5 decimals."""
    return Fraction(text) / 100 if len(text) < 20 and re.fullmatch(r"[0-9]*(?:\.[0-9]{1,5})?", text) and text and Fraction(text) <= 100 else None


def real_day(text: str) -> date | None:
    try:
        return date.fromisoformat(text) if re.fullmatch(DAY["pattern"], text) else None
    except ValueError:
        return None


def asked_day(text: str, what: str) -> str:
    if real_day(text) is None:
        raise fail(400, f"{what} must be a real date, as yyyy-MM-dd")
    return text


def moment(text: str) -> datetime | None:
    """A time with its zone, or None; second 60 is the next minute's first."""
    found = re.fullmatch(r"([0-9]{4}-[0-9]{2}-[0-9]{2})[Tt]([0-9]{2}:[0-9]{2}):([0-9]{2})(?:\.[0-9]+)?([Zz]|[+-][0-9]{2}:[0-9]{2})", text)
    try:
        leap = found is not None and found[3] == "60"
        return found and (datetime.fromisoformat(f"{found[1]}T{found[2]}:{'59' if leap else found[3]}{found[4].upper()}") + timedelta(seconds=leap)).astimezone(UTC)
    except (ValueError, OverflowError):
        return None


def asked_moment(text: str, what: str) -> datetime:
    if (found := moment(text)) is None:
        raise fail(400, f"{what} must be a real date and time with seconds and time zone, such as 2026-01-31T23:59:59Z")
    return found


def written(time: datetime) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ").rjust(20, "0")  # strftime writes a year below 1000 without its zeros


def fields(item: Any) -> Iterator[tuple[str, Any]]:
    """Every field in the data, whatever holds it."""
    if isinstance(item, dict):
        for key, inner in item.items():
            yield key, inner
            yield from fields(inner)
    elif isinstance(item, list):
        for inner in item:
            yield from fields(inner)


def spellings(text: str) -> set[str]:
    """What texts are searched by: Smith & Sons is also Smith and Sons."""
    plain = "".join(letter for letter in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(letter))
    return {"".join(filter(str.isalnum, plain.replace("&", word))) for word in ("", "and")} - {""} or {text.casefold()}


def matches(asked: str | None, text: str) -> bool:
    return asked is None or bool(text) and any(part in whole for part in spellings(asked) for whole in spellings(text))


def kept(**given: Any) -> dict:
    """Those that are given."""
    return {key: item for key, item in given.items() if item is not None}


def unblanked(item: Any, *keys: str) -> Any:
    """``item`` without those of ``keys`` that are empty, which the toolkit reads as not given."""
    return {key: inner for key, inner in item.items() if key not in keys or inner not in ("", [])} if isinstance(item, dict) else item


def wrong_field(item: Any) -> str | None:
    """What is wrong with a text of an invoice's parties or items."""
    for key, inner in fields(item):
        if isinstance(inner, str) and len(inner) > LENGTHS.get(key, len(inner)):
            return f"{key} length should be at most {LENGTHS[key]} characters"
        if key == "email_address" and not re.fullmatch(EMAIL, inner):
            return f"email_address: {inner!r} is not an email address"
        if key == "address" and "country_code" not in inner:
            return "address: country_code is required"
        if key == "national_number" and not re.fullmatch("[0-9]{1,14}", inner):
            return "national_number must be 1 to 14 digits"
        if key == "phones" and not all(re.fullmatch("[0-9]{1,3}", phone["country_code"]) for phone in inner):
            return "phones: country_code must be the calling code, 1 to 3 digits"
    return None


def totals(invoice: dict) -> dict[str, int]:
    """What an invoice's lines add up to."""
    added = Counter(items=0, discount=0, tax=0, shipping=invoice.get("shipping_cost", 0))
    for item in invoice["items"]:
        line, less = rounded(Fraction(item["quantity"]) * item["unit_amount"]), item.get("discount", {})
        off = less["amount"] if "amount" in less else rounded(line * percent(less.get("percent", "0")))
        added.update(items=line, discount=off, tax=rounded((line - off) * percent(item["tax"]["percent"])) if "tax" in item else 0)
    return dict(added) | {"total": added["items"] - added["discount"] + added["tax"] + added["shipping"]}


def wrong_invoice(invoice: dict) -> str | None:
    """What PayPal would not take in an invoice, or in one of the data."""
    if wrong := wrong_field(invoice):
        return wrong
    for item in invoice["items"]:
        if not re.fullmatch(r"-?[0-9]+(?:\.[0-9]{1,5})?", item["quantity"]) or abs(Fraction(item["quantity"])) > UNIT_MOST:
            return f"quantity must be a number from -{UNIT_MOST} to {UNIT_MOST} with at most five decimal places"
        if abs(item["unit_amount"]) > UNIT_MOST * (1 if invoice["currency_code"] in WHOLE else 100):
            return f"unit_amount must be from -{UNIT_MOST} to {UNIT_MOST}"
        less = item.get("discount", {"percent": "0"})
        if len(less) != 1 or any(percent(part["percent"]) is None for part in (less, item.get("tax", {})) if "percent" in part):
            return "a tax or discount percent must be from 0 to 100 with at most five decimals, and a discount has either percent or amount"
        if "amount" in less and less["amount"] > max(rounded(Fraction(item["quantity"]) * item["unit_amount"]), 0):
            return "a discount cannot be more than its line's amount"
    if not 0 < totals(invoice)["total"] <= MOST:
        return "the invoice's total must be more than zero, and not too large"
    if "minimum_partial_payment" in invoice and not (invoice.get("allow_partial_payment") and invoice["minimum_partial_payment"] <= totals(invoice)["total"]):
        return "a minimum partial payment needs allow_partial_payment, and cannot be more than the total"
    return None


def order_totals(order: dict) -> dict[str, int]:
    added = {"items": sum(item["quantity"] * item["unit_amount"] for item in order["items"]), "tax": sum(item["quantity"] * item.get("tax", 0) for item in order["items"])}
    added |= {"shipping": order.get("shipping_cost", 0), "discount": order.get("discount", 0)}
    return added | {"total": added["items"] + added["tax"] + added["shipping"] - added["discount"]}


def received(transaction: dict) -> bool:
    return transaction["amount"] > 0 and transaction["event_code"].startswith("T00")


class PayPal(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = f"{self.today.isoformat()}T00:00:00Z"
        for key, text in fields(self.state):
            if key == "time" or key.endswith("_time") or key in AHEAD:
                if moment(text) is None or text > self.now and key not in AHEAD:
                    raise ValueError(f"{key}: {text} is not a real time, or is after the start of the run's date")
            elif key == "date" or key.endswith("_date"):
                if real_day(text) is None or key == "date" and text > self.now[:10]:
                    raise ValueError(f"{key}: {text} is not a real date, or is a payment's after the run's")
        self.tables = {name: {row["id"]: row for row in self.state.get(name, [])} for name in LISTS if name != "shipments"}
        for name, table in self.tables.items():
            if len(table) != len(self.state.get(name, [])):
                raise ValueError(f"{name}: two have the same id")
        if set(self.tables["orders"]) & set(self.tables["transactions"]):
            raise ValueError("orders, transactions: one of each have the same id")
        self.refunds: dict[str, list[dict]] = {}  # of each payment, in their order
        self.tied = {payment["payment_id"]: invoice for invoice in self.state.get("invoices", []) for payment in invoice.get("payments", []) if payment["method"] == "PAYPAL"}
        for name, check in (("transactions", self.wrong_transaction), ("orders", self.wrong_order), ("invoices", self.wrong_data_invoice), ("disputes", self.wrong_dispute),
                ("plans", self.wrong_plan), ("subscriptions", self.wrong_subscription)):
            for row in self.state.get(name, []):
                if wrong := check(row):
                    raise ValueError(f"{name}: {row['id']}: {wrong}")
        numbers = [invoice["invoice_number"] for invoice in self.state.get("invoices", [])]
        payments = [payment["payment_id"] for invoice in self.state.get("invoices", []) for payment in invoice.get("payments", [])]
        parcels = [(parcel["transaction_id"], parcel["tracking_number"]) for parcel in self.state.get("shipments", [])]
        argued = [dispute["transaction_id"] for dispute in self.state.get("disputes", []) if dispute["status"] != "RESOLVED"]
        settled = [dispute["refund_id"] for dispute in self.state.get("disputes", []) if "refund_id" in dispute]
        for what, those in (("two invoices have the same number", numbers), ("a payment is recorded twice", payments), ("a shipment is there twice", parcels),
                ("two open disputes are of one transaction", argued), ("two disputes have the same refund", settled)):
            if len(set(those)) != len(those):
                raise ValueError(what)
        for parcel in self.state.get("shipments", []):
            if not (payment := self.arrived(parcel["transaction_id"])) or parcel["update_time"] < payment["time"]:
                raise ValueError(f"shipments: {parcel['tracking_number']}: it is not of a payment received, or was updated before the payment")
        if not re.fullmatch(EMAIL, self.state["user"]["email"]):
            raise ValueError("user: email is not an email address")

    # What is wrong with a row of the data, or None.

    def arrived(self, transaction_id: str) -> dict | None:
        """The successful payment to the seller of that ID."""
        found = self.tables["transactions"].get(transaction_id)
        return found if found and received(found) and found["status"] == "S" else None

    def wrong_transaction(self, row: dict) -> str | None:
        kind, reference = row.get("reference_type"), row.get("reference_id")
        if not row["amount"] or (kind is None) != (reference is None):
            return "amount is zero, or it has one of reference_id and reference_type without the other"
        if kind and reference not in self.tables[{"ODR": "orders", "TXN": "transactions", "SUB": "subscriptions"}[kind]]:
            return f"reference_id: there is no {reference}"
        if row.get("fee", 0) > abs(row["amount"]):
            return "its fee is more than its amount"
        if kind == "ODR" and self.tables["orders"][reference].get("capture_id") != row["id"]:
            return "its order's capture_id is another"
        if row.get("invoice_id") in self.tables["invoices"] and self.tied.get(reference if row["event_code"] == "T1107" else row["id"], {}).get("id") != row["invoice_id"]:
            return "invoice_id is an invoice that does not have this payment among its payments"
        if row["event_code"] == "T1107" and row["amount"] < 0:
            if kind != "TXN" or not (payment := self.arrived(reference)) or row["status"] != "S" or row["time"] < payment["time"] or row["currency_code"] != payment["currency_code"] or row.get("fee"):
                return "a refund made is successful, without fee, and of an earlier payment received in its currency, its TXN reference"
            self.refunds.setdefault(reference, []).append(row)
            if self.left(payment) < 0:
                return "more is refunded than was paid"
        return None

    def wrong_order(self, row: dict) -> str | None:
        capture = self.tables["transactions"].get(row.get("capture_id", ""))
        if row["status"] == "COMPLETED":
            if (not capture or capture["amount"] != order_totals(row)["total"] or capture["currency_code"] != row["currency_code"]
                    or capture.get("reference_id") != row["id"] or capture["time"] < row["create_time"]):
                return "capture_id must be a transaction of its total, after it was made, with it as the ODR reference"
        elif "capture_id" in row or (row["status"] == "APPROVED") != ("fee" in row):
            return "only a COMPLETED order has capture_id, and an APPROVED one must have fee"
        if "payer" not in row and row["status"] in ("APPROVED", "COMPLETED") or "payer" in row and not re.fullmatch(EMAIL, row["payer"]["email_address"]):
            return "an APPROVED or COMPLETED order has its payer, with an email address"
        if "shipping_address" in row and "country_code" not in row["shipping_address"]:
            return "shipping_address: country_code is required"
        return None if 0 < order_totals(row)["total"] <= MOST and row.get("fee", 0) <= order_totals(row)["total"] else "its total must be above zero, not too large, and not below its fee"

    def wrong_data_invoice(self, row: dict) -> str | None:
        if wrong := wrong_invoice(row):
            return wrong
        person = row["primary_recipients"][0].get("billing_info", {})
        if not any(person.get(key) for key in ("business_name", "name", "email_address")) or row["status"] == "SENT" and "email_address" not in person:
            return "its recipient's billing_info has a name, business_name or email_address, and the email_address when it is SENT"
        status, sent, cancelled = row["status"], row.get("sent_time"), row.get("cancel_time")
        if row.get("due_date", "9999") < row["invoice_date"] or row.get("invoicer", {}).get("email_address", self.state["user"]["email"]) != self.state["user"]["email"]:
            return "it is due before its date, or invoicer has an email address that is not the user's"
        if (status in ("DRAFT", "SCHEDULED")) != (sent is None) or (status == "CANCELLED") != (cancelled is not None) or not row["create_time"] <= (sent or self.now) <= (cancelled or self.now):
            return "sent_time is for one that was sent, cancel_time for a CANCELLED one, both after create_time"
        if status == "SCHEDULED" and row["invoice_date"] <= self.now[:10] or sent and row["invoice_date"] > sent[:10]:
            return "a SCHEDULED one has a date after the run's, and one that was sent was so on its date or later"
        for payment in row.get("payments", []):
            paid = self.arrived(payment["payment_id"])
            if payment["method"] == "PAYPAL" and (not paid or (paid["amount"], paid["currency_code"], paid["time"][:10]) != (payment["amount"], row["currency_code"], payment["date"])):
                return "a PAYPAL payment is a transaction received, with its amount, currency and day"
        if self.due(row) < 0 or status != self.settled(row):
            return f"its status, {status}, and payments do not agree: {self.settled(row)} is what they make it"
        notices = row.get("notices", [])
        days = Counter(notice["time"][:10] for notice in notices if notice["type"] == "REMIND")
        # When each kind can have been sent, the first and the last time; none of a kind that is not here.
        spans = {"SEND": (row["create_time"], sent or self.now)} if status != "DRAFT" else {}
        spans |= {"REMIND": (sent, cancelled or self.now)} if sent and status != "SHARED" else {}
        spans |= {"CANCEL": (cancelled, cancelled)} if cancelled else {}
        if any(notice["type"] not in spans or not spans[notice["type"]][0] <= notice["time"] <= spans[notice["type"]][1] for notice in notices) or max(days.values(), default=0) > REMINDERS_A_DAY:
            return f"its notices do not fit its status and times, or are more than {REMINDERS_A_DAY} reminders in a day"
        return None

    def wrong_dispute(self, row: dict) -> str | None:
        payment, resolved = self.arrived(row["transaction_id"]), row["status"] == "RESOLVED"
        if not payment or not payment["time"] <= row["create_time"] <= row["update_time"] or row["amount"] > payment["amount"] or not resolved and row["amount"] > self.left(payment):
            return "it must be of an earlier payment received, and an open one of no more than is left of it"
        refunds = {refund["id"] for refund in self.refunds.get(payment["id"], []) if -refund["amount"] >= row["amount"] and row["create_time"] <= refund["time"] <= row["update_time"]}
        if resolved != ("outcome" in row) or (row.get("outcome") == "RESOLVED_BUYER_FAVOUR") != ("refund_id" in row) or "refund_id" in row and row["refund_id"] not in refunds:
            return "a RESOLVED one has outcome, and one RESOLVED_BUYER_FAVOUR refund_id, a refund of its payment, of its amount or more, made while it was open"
        until = self.tables["transactions"][row["refund_id"]]["time"] if "refund_id" in row else row["update_time"] if resolved else "9999"
        if any(row["create_time"] < refund["time"] < until for refund in self.refunds.get(payment["id"], [])):
            return "its payment was refunded in part while it was open"
        if any(not payment["time"] <= said["time"] <= row["update_time"] for said in row.get("messages", [])):
            return "a message is from before the payment, or after update_time"
        due = {"WAITING_FOR_SELLER_RESPONSE": "seller_response_due", "WAITING_FOR_BUYER_RESPONSE": "buyer_response_due"}.get(row["status"])
        return "the answer it waits for is overdue" if due and row.get(due, self.now) < self.now else None

    def wrong_plan(self, row: dict) -> str | None:
        kinds = [cycle["tenure_type"] for cycle in row["cycles"]]
        if kinds != sorted(kinds, reverse=True) or kinds.count("REGULAR") != 1 or any(cycle["tenure_type"] == "TRIAL" and "total_cycles" not in cycle for cycle in row["cycles"]):
            return "its cycles are at most two TRIAL ones, with total_cycles, and then one REGULAR"
        return None if percent(row.get("tax", {"percent": "0"})["percent"]) is not None else "tax: percent must be from 0 to 100"

    def wrong_subscription(self, row: dict) -> str | None:
        if row["plan_id"] not in self.tables["plans"] or not re.fullmatch(EMAIL, row["subscriber"]["email_address"]):
            return "there is no such plan, or its subscriber's email address is none"
        if (row["status"] == "ACTIVE") != ("next_billing" in row) or row.get("next_billing", self.now) < self.now \
                or row["status_time"] < row["create_time"] or len(row.get("status_change_note", "")) > 128:
            return "an ACTIVE one, and no other, has next_billing, not before now; status_time is not before create_time; the note has at most 128 characters"
        plan, ended = self.tables["plans"][row["plan_id"]], row["status"] in ("SUSPENDED", "CANCELLED", "EXPIRED")
        if plan["status"] == "CREATED" or not plan["create_time"] <= row["create_time"] <= row["start_time"] or ended and row["status_time"] < row["start_time"] \
                or row["start_time"] > self.now and row["status"] not in ("APPROVAL_PENDING", "APPROVED"):
            return "it is after its plan, which is not only CREATED, and starts after it was made, before it was suspended or ended, and after now only when APPROVAL_PENDING or APPROVED"
        longest = max({"DAY": 1, "WEEK": 7, "MONTH": 31, "YEAR": 366}[cycle["interval_unit"]] * cycle["interval_count"] for cycle in plan["cycles"])
        if "next_billing" in row and moment(row["next_billing"]) > moment(self.now) + timedelta(longest):
            return "next_billing is more than one cycle of its plan away"
        rate, setup = Fraction(0) if plan.get("tax", {"inclusive": True})["inclusive"] else percent(plan["tax"]["percent"]), plan.get("setup_fee", 0)
        prices = {line + rounded(line * rate) for cycle in plan["cycles"] if (line := cycle["price"] * row.get("quantity", 1))}
        for paid in self.state.get("transactions", []):
            if paid.get("reference_id") == row["id"] and paid["amount"] > 0:
                if paid["event_code"] != "T0002" or paid["currency_code"] != plan["currency_code"] or paid["amount"] not in prices | {price + setup for price in prices} | {setup}:
                    return f"its payment {paid['id']} is not a T0002 of a cycle's price, with tax, times the quantity, with or without the setup fee"
                if row["status"] in ("APPROVAL_PENDING", "APPROVED") or paid["time"] < row["create_time"] or row["status"] in ("CANCELLED", "EXPIRED") and paid["time"] > row["status_time"]:
                    return f"its payment {paid['id']} is from before it was made and approved, or after it ended"
        return None

    # What is derived from the state.

    def found(self, name: str, item_id: str, where: str) -> dict:
        if (item := self.tables[name].get(item_id)) is None:
            raise fail(404, f"there is no {name[:-1]} {item_id}. {where}")
        return item

    def invoice(self, invoice_id: str) -> dict:
        return self.found("invoices", invoice_id, "list_invoices gives the IDs, which are not the invoice numbers")

    def refunded(self, payment: dict) -> int:
        return -sum(refund["amount"] for refund in self.refunds.get(payment["id"], []))

    def left(self, payment: dict) -> int:
        return payment["amount"] - self.refunded(payment)

    def paid(self, invoice: dict) -> int:
        return sum(payment["amount"] for payment in invoice.get("payments", []))

    def due(self, invoice: dict) -> int:
        return totals(invoice)["total"] - self.paid(invoice)

    def returned(self, invoice: dict) -> list[dict]:
        """The refunds of an invoice's payments."""
        return [refund for payment in invoice.get("payments", []) if payment["method"] == "PAYPAL" for refund in self.refunds.get(payment["payment_id"], [])]

    def settled(self, invoice: dict) -> str:
        """The status an invoice's payments and refunds give it."""
        paid, back = self.paid(invoice), -sum(refund["amount"] for refund in self.returned(invoice))
        if back:
            return "REFUNDED" if back == paid else "PARTIALLY_REFUNDED"
        if paid:
            return "PARTIALLY_PAID" if self.due(invoice) else "PAID"
        return invoice["status"] if invoice["status"] in ("DRAFT", "SCHEDULED", "SHARED", "CANCELLED") else "SENT"

    def dispute_on(self, payment: dict) -> dict | None:
        return next((dispute for dispute in self.state.get("disputes", []) if dispute["transaction_id"] == payment["id"] and dispute["status"] != "RESOLVED"), None)

    def new_id(self, name: str, form: str, digits: int) -> str:
        """An ID no other has: ``form`` with 16 or fewer digits in it."""
        for _ in count():
            number = f"{self.new_number():0{digits}d}"
            made = form.format(*(number[at:at + 4] for at in range(0, 16, 4))) if digits == 16 else form + number
            if made not in self.tables[name] and (name != "transactions" or made not in self.tables["orders"]):
                return made

    def add(self, name: str, row: dict) -> dict:
        self.state.setdefault(name, []).append(row)
        return row

    def page(self, items: list, page: float, size: float, path: str | None = None) -> tuple[list, dict]:
        """A page of ``items``, and the link to the next when there is one and ``path``."""
        if page != int(page) or size != int(size):
            raise fail(400, "page and page_size must be whole numbers")
        page, size = int(page), int(size)
        more = {"links": [{"href": f"https://api-m.paypal.com{path}?page={page + 1}&page_size={size}", "rel": "next", "method": "GET"}]} if path and page * size < len(items) else {}
        return items[(page - 1) * size:page * size], more

    def counted(self, items: list, size: float) -> dict:
        return {"total_items": len(items), "total_pages": -(-len(items) // int(size))}

    def newest(self, name: str) -> list[dict]:
        """By their create_time; of two at one time the later in the list first."""
        return sorted(reversed(self.state.get(name, [])), key=lambda row: row["create_time"], reverse=True)

    # Invoices.

    def show_invoice(self, invoice: dict, whole: bool) -> dict:
        currency, sums, email = invoice["currency_code"], totals(invoice), self.state["user"]["email"]
        view = f"https://www.paypal.com/invoice/p/#{invoice['id'].removeprefix('INV2').replace('-', '')}"
        metadata = kept(create_time=invoice["create_time"], created_by=email, first_sent_time=invoice.get("sent_time"), last_sent_time=invoice.get("sent_time"), cancel_time=invoice.get("cancel_time"),
                        recipient_view_url=view if "sent_time" in invoice else None)
        terms = {"payment_term": {"term_type": "DUE_ON_DATE_SPECIFIED", "due_date": invoice["due_date"]}} if "due_date" in invoice else {}
        detail = {key: invoice[key] for key in ("invoice_number", "reference", "currency_code", "note", "invoice_date") if key in invoice} | terms | {"metadata": metadata}
        shown = {"id": invoice["id"], "status": invoice["status"], "detail": detail} | kept(invoicer=invoice.get("invoicer")) | {"primary_recipients": invoice["primary_recipients"]}
        amount = money(sums["total"], currency)
        if whole:
            shown["items"] = [item | {"unit_amount": money(item["unit_amount"], currency)}
                              | ({"discount": {"amount": money(item["discount"]["amount"], currency)}} if "amount" in item.get("discount", {}) else {}) for item in invoice["items"]]
            minimum = {"minimum_amount_due": money(invoice["minimum_partial_payment"], currency)} if "minimum_partial_payment" in invoice else {}
            theme = {"theme": {"primary_color": invoice["theme_color"]}} if "theme_color" in invoice else {}
            shown["configuration"] = {"tax_calculated_after_discount": True, "tax_inclusive": False, "allow_tip": invoice.get("allow_tip", False),
                "partial_payment": {"allow_partial_payment": invoice.get("allow_partial_payment", False)} | minimum} | theme
            amount["breakdown"] = {"item_total": money(sums["items"], currency), "discount": {"item_discount": money(sums["discount"], currency)}, "tax_total": money(sums["tax"], currency),
                "shipping": {"amount": money(sums["shipping"], currency)}}
        shown |= {"amount": amount, "due_amount": money(self.due(invoice), currency)}
        if invoice.get("payments"):
            made = [{"type": "PAYPAL" if payment["method"] == "PAYPAL" else "EXTERNAL",
                "payment_date": payment["date"]} | {key: payment[key] for key in payment if key != "date"} | {"amount": money(payment["amount"], currency)} for payment in invoice["payments"]]
            shown["payments"] = {"paid_amount": money(self.paid(invoice), currency)} | ({"transactions": made} if whole else {})
        if back := self.returned(invoice):
            made = [{"type": "PAYPAL", "refund_id": refund["id"], "refund_date": refund["time"][:10], "amount": money(-refund["amount"], currency), "method": "PAYPAL"} for refund in back]
            shown["refunds"] = {"refund_amount": money(-sum(refund["amount"] for refund in back), currency)} | ({"transactions": made} if whole else {})
        return shown

    def next_number(self) -> str:
        """One more than the number of the invoice made last, the first that is free."""
        numbers = [invoice["invoice_number"] for invoice in self.newest("invoices")]
        found = re.fullmatch(r"(.*?)([0-9]+)([^0-9]*)", numbers[0], re.DOTALL) if numbers else None
        before, last, after = found.groups() if found else (f"{numbers[0][:20]}-" if numbers else "", "0000", "")
        made = next(text for step in count(1) if (text := f"{before}{int(last) + step:0{len(last)}d}{after}") not in numbers)
        if len(made) > LENGTHS["invoice_number"]:
            raise fail(400, "the last invoice number cannot be counted on; give an invoice_number")
        return made

    def create_invoice(self, currency_code: str, primary_recipients: list, items: list, invoice_number: str | None = None, invoice_date: str | None = None, shipping_cost: str | None = None,
                       enable_pay_by_bank: bool = False, pay_by_bank_exclusive_above_threshold: bool = False, minimum_partial_payment_amount: str | None = None, **given) -> dict:
        if currency_code not in CURRENCIES:
            raise fail(400, f"Currency code is not supported. PayPal takes {', '.join(CURRENCIES)}")
        if enable_pay_by_bank or pay_by_bank_exclusive_above_threshold:
            raise fail(422, "PAY_BY_BANK is not available for this account. Leave out enable_pay_by_bank and pay_by_bank_exclusive_above_threshold")
        if len(primary_recipients) != 1 or not any(primary_recipients[0].get("billing_info", {}).get(key) for key in ("business_name", "name", "email_address")):
            raise fail(400, "give exactly one recipient, with billing_info that has a name, a business_name or an email_address. For several recipients, create an invoice for each")
        if not 1 <= len(items) <= 100 or not all(item["name"].strip() for item in items):
            raise fail(400, "an invoice has 1 to 100 items, each with a name")
        number = invoice_number if (invoice_number or "").strip() else self.next_number()
        if number in {invoice["invoice_number"] for invoice in self.state.get("invoices", [])}:
            raise fail(422, f"Invoice number {number} already exists. Give another, or leave it out for the next free one")
        address = {"address_line_1": "address_line_1", "address_line_2": "address_line_2", "city": "admin_area_2", "state": "admin_area_1", "postal_code": "postal_code",
            "country_code": "country_code"}
        about = {key.removeprefix("invoicer_"): text for key, text in given.items() if key.startswith("invoicer_")}
        invoicer = kept(**{key: about.get(key) for key in ("business_name", "email_address", "tax_id")}, name={key: about[key] for key in ("given_name", "surname") if key in about} or None,
                        address={name: about[key] for key, name in address.items() if key in about} or None)
        if invoicer.get("email_address", self.state["user"]["email"]).casefold() != self.state["user"]["email"].casefold():
            raise fail(422, f"User is not associated with paypal based on invoicer email. This account's is {self.state['user']['email']}")
        lines = []
        for item in items:
            line = item | {"unit_amount": in_units(item["unit_amount"], currency_code, "unit_amount")}
            if "item_date" in item:
                asked_day(item["item_date"], "item_date")
            if "discount" in item and not item["discount"]:
                del line["discount"]
            elif "amount" in item.get("discount", {}):
                line["discount"] = item["discount"] | {"amount": self.not_below_zero(item["discount"]["amount"], currency_code, "discount")}
            lines.append(line)
        priced = {"currency_code": currency_code}
        minimum = in_units(priced | {"value": minimum_partial_payment_amount}, currency_code, "minimum_partial_payment_amount") if minimum_partial_payment_amount is not None else None
        if minimum is not None and minimum < 1:
            raise fail(400, "minimum_partial_payment_amount must be more than zero")
        invoice = {
            "id": self.new_id("invoices", "INV2-{}-{}-{}-{}", 16), "invoice_number": number, "status": "DRAFT", "currency_code": currency_code,
            "invoice_date": asked_day(invoice_date or self.today.isoformat(), "invoice_date"),
            "primary_recipients": primary_recipients, "items": lines, "create_time": self.now,
        }
        invoice |= {key: given[key] for key in ("reference", "note", "allow_tip", "theme_color", "allow_partial_payment") if key in given}
        invoice |= kept(invoicer=invoicer or None, minimum_partial_payment=minimum, shipping_cost=None if shipping_cost is None else self.not_below_zero(priced | {"value": shipping_cost},
            currency_code, "shipping_cost"))
        if "email_address" in invoicer:
            invoicer["email_address"] = self.state["user"]["email"]
        if wrong := wrong_invoice(invoice):
            raise fail(400, wrong)
        self.add("invoices", invoice)
        return {"rel": "self", "href": f"https://api-m.paypal.com/v2/invoicing/invoices/{invoice['id']}", "method": "GET"}

    def not_below_zero(self, given: dict, currency: str, what: str) -> int:
        if (units := in_units(given, currency, what)) < 0:
            raise fail(400, f"{what} cannot be below zero")
        return units

    def invoices_page(self, invoices: list[dict], page: float, page_size: float, total_required: bool, path: str) -> dict:
        shown, links = self.page(invoices, page, page_size, path)
        return (self.counted(invoices, page_size) if total_required else {}) | {"items": [self.show_invoice(invoice, False) for invoice in shown]} | links

    def list_invoices(self, page: float, page_size: float, total_required: bool = False) -> dict:
        return self.invoices_page(self.newest("invoices"), page, page_size, total_required, "/v2/invoicing/invoices")

    def get_invoice(self, invoice_id: str) -> dict:
        return self.show_invoice(self.invoice(invoice_id), True)

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """What the toolkit's own schemas do first: drop what a client blanked instead of leaving out, and take a plain date
        for a time."""
        def land(party: Any) -> Any:
            return party | {"address": unblanked(party["address"], "country_code")} if isinstance(party, dict) and "address" in party else party

        if tool["name"] in ("create_refund", "update_shipment_tracking"):
            return unblanked(arguments, "note_to_payer", "new_tracking_number")  # ours, not the toolkit's
        if tool["name"] == "record_payment_for_invoice":
            arguments = unblanked(arguments, "payment_id", "payment_date", "payment_date_time")
            return arguments | {"shipping_info": land(arguments["shipping_info"])} if "shipping_info" in arguments else arguments
        if tool["name"] == "create_invoice" and isinstance(people := arguments.get("primary_recipients"), list):
            return arguments | {"primary_recipients": [person | {key: land(person[key]) for key in ("billing_info", "shipping_info") if key in person}
                                                         if isinstance(person, dict) else person for person in people]}
        if tool["name"] == "search_invoicing" and isinstance(filters := arguments.get("invoice_filters"), dict):
            filters = {key: item for key, item in filters.items() if item != [] and not (isinstance(item, str) and not item.strip())}
            for key, ends in (("total_amount_range", ("lower_amount", "upper_amount")),
                              *((name, ("start", "end")) for name in ("invoice_date_range", "due_date_range", "payment_date_range", "creation_date_range"))):
                if isinstance(limits := filters.get(key), dict):
                    values = [limits.get(end) if ends[0] == "start" else (limits.get(end) or {}).get("value") if isinstance(limits.get(end) or {}, dict) else limits[end] for end in ends]
                    if not any(values):
                        del filters[key]
                    elif key in ("payment_date_range", "creation_date_range"):
                        filters[key] = limits | {end: f"{text}T{clock}Z" for end, text, clock in zip(ends, values, ("00:00:00", "23:59:59"), strict=True) if isinstance(text, str)
                            and re.fullmatch(DAY["pattern"], text)}
            return arguments | {"invoice_filters": filters}
        return arguments

    def search_invoicing(self, resource_type: str, page: int, page_size: int, total_required: bool, invoice_filters: dict | None = None, recurring_series_filters: dict | None = None) -> dict:
        def empty(item: Any) -> bool:
            return item in (None, []) or isinstance(item, str) and not item.strip() or isinstance(item, dict) and all(map(empty, item.values()))

        if resource_type == "recurring_series":
            if not empty(invoice_filters):
                raise stopped("invoice_filters cannot be set when resource_type is 'recurring_series' -- use recurring_series_filters instead.")
            return {"total_items": 0, "total_pages": 0, "items": []}
        if not empty(recurring_series_filters):
            raise stopped("recurring_series_filters cannot be set when resource_type is 'invoice' -- use invoice_filters instead.")
        asked = invoice_filters or {}
        if "currency_code" in asked and asked["currency_code"] not in CURRENCIES:
            raise fail(400, f"Currency code is not supported. PayPal takes {', '.join(CURRENCIES)}")
        used = LISTS["invoices"]["items"]["properties"]["status"]["enum"]
        if "status" in asked and not set(asked["status"]) & set(used):
            raise fail(422, f"no invoice of this account ever has the status {' or '.join(asked['status'])}. They have {', '.join(used)}; the unpaid ones are SENT, SHARED or PARTIALLY_PAID")
        days = {key: tuple(asked_day(asked[key][end], f"{key}.{end}") for end in ("start", "end")) for key in ("invoice_date_range", "due_date_range") if key in asked}
        times = {key: tuple(asked_moment(asked[key][end], f"{key}.{end}") for end in ("start", "end")) for key in ("payment_date_range", "creation_date_range") if key in asked}
        amounts = asked.get("total_amount_range")
        currency = amounts and amounts["lower_amount"]["currency_code"]
        if amounts and currency not in CURRENCIES:
            raise fail(400, "total_amount_range: Currency code is not supported")
        total = amounts and tuple(in_units(amounts[end], currency, f"total_amount_range.{end}") for end in ("lower_amount", "upper_amount"))
        for key, (first, last) in (days | times | ({"total_amount_range": total} if total else {})).items():
            if first > last:
                raise fail(400, f"{key}: its start is after its end")

        def fits(invoice: dict) -> bool:
            person = invoice["primary_recipients"][0].get("billing_info", {})
            texts = {
                "recipient_email": person.get("email_address", ""), "recipient_first_name": person.get("name", {}).get("given_name", ""),
                "recipient_last_name": person.get("name", {}).get("surname", ""),
                "recipient_business_name": person.get("business_name", ""), "invoice_number": invoice["invoice_number"], "reference": invoice.get("reference", ""),
            }
            when = {
                "invoice_date_range": [invoice["invoice_date"]], "due_date_range": [invoice["due_date"]] if "due_date" in invoice else [], "creation_date_range": [moment(invoice["create_time"])],
                "payment_date_range": [moment(f"{payment['date']}T00:00:00Z") for payment in invoice.get("payments", [])],
            }
            return (
                all(matches(asked.get(key), text) for key, text in texts.items()) and invoice["status"] in asked.get("status", [invoice["status"]])
                and asked.get("currency_code", invoice["currency_code"]) == invoice["currency_code"]
                and all(any(first <= time <= last for time in when[key]) for key, (first, last) in (days | times).items())
                and (not total or invoice["currency_code"] == currency and total[0] <= totals(invoice)["total"] <= total[1])
            )

        return self.invoices_page(list(filter(fits, self.newest("invoices"))), page, page_size, total_required, "/v2/invoicing/search-invoices")

    def notice(self, invoice: dict, kind: str, send_to_recipient: bool, additional_recipients: list[str] | None, **texts: str | None) -> None:
        """The email about an invoice."""
        if len(additional_recipients or []) > 100 or any(not re.fullmatch(EMAIL, address) or len(address) > 254 for address in additional_recipients or []):
            raise fail(400, "additional_recipients must be at most 100 email addresses")
        if any(len(text or "") > 4000 for text in texts.values()):
            raise fail(400, "a subject or note has at most 4000 characters")
        invoice.setdefault("notices", []).append({"type": kind, "time": self.now, "send_to_recipient": send_to_recipient} | kept(additional_recipients=additional_recipients, **texts))

    def send_invoice(self, invoice_id: str, note: str | None = None, send_to_recipient: bool = True, additional_recipients: list[str] | None = None) -> dict:
        invoice = self.invoice(invoice_id)
        if invoice["status"] == "CANCELLED":
            raise fail(422, "a cancelled invoice cannot be sent. Create a new one")
        if invoice["status"] == "DRAFT":
            self.notice(invoice, "SEND", send_to_recipient, additional_recipients, note=note)
            if invoice["invoice_date"] > self.today.isoformat():
                invoice["status"] = "SCHEDULED"
            else:
                invoice["status"] = "SENT" if send_to_recipient and "email_address" in invoice["primary_recipients"][0]["billing_info"] else "SHARED"
                invoice["sent_time"] = self.now
        if invoice["status"] == "SCHEDULED":
            return {"rel": "self", "href": f"https://api-m.paypal.com/v2/invoicing/invoices/{invoice_id}", "method": "GET"}
        return {"rel": "payer-view", "href": self.show_invoice(invoice, False)["detail"]["metadata"]["recipient_view_url"], "method": "GET"}

    def send_invoice_reminder(self, invoice_id: str, subject: str | None = None, note: str | None = None, additional_recipients: list[str] | None = None) -> str:
        invoice = self.invoice(invoice_id)
        if invoice["status"] not in ("SENT", "PARTIALLY_PAID"):
            raise fail(422, f"You cannot remind an invoice which is in {invoice['status']} status. Only UNPAID, SENT and PARTIALLY_PAID invoices can be reminded.")
        if sum(notice["type"] == "REMIND" and notice["time"] >= self.today.isoformat() for notice in invoice.get("notices", [])) >= REMINDERS_A_DAY:
            raise fail(422, f"only {REMINDERS_A_DAY} reminders can be sent in a day. Send the next one tomorrow")
        self.notice(invoice, "REMIND", True, additional_recipients, subject=subject, note=note)
        return '""'

    def cancel_sent_invoice(self, invoice_id: str, note: str | None = None, send_to_recipient: bool = True, additional_recipients: list[str] | None = None) -> dict:
        invoice = self.invoice(invoice_id)
        refused = {
            "DRAFT": "Draft invoice cannot be canceled. Use delete_invoice", "SCHEDULED": "Cannot cancel a scheduled invoice. Use delete_invoice", "CANCELLED": "Invoice is already cancelled.",
            **dict.fromkeys(("PAID", "PARTIALLY_PAID"), "Cannot cancel a paid or partially paid invoice."),
            **dict.fromkeys(("REFUNDED", "PARTIALLY_REFUNDED"), "Cannot cancel a refunded or partially refunded invoice."),
        }
        if invoice["status"] in refused:
            raise fail(422, refused[invoice["status"]])
        self.notice(invoice, "CANCEL", send_to_recipient, additional_recipients, note=note)
        invoice |= {"status": "CANCELLED", "cancel_time": self.now}
        return {"success": True, "invoice_id": invoice_id}

    def delete_invoice(self, invoice_id: str) -> dict:
        invoice = self.invoice(invoice_id)
        if invoice["status"] not in ("DRAFT", "SCHEDULED"):
            raise fail(422, f"only a draft or scheduled invoice can be deleted, and this one is {invoice['status']}. Use cancel_sent_invoice for one that was sent")
        self.state["invoices"].remove(invoice)
        return {"success": True, "invoice_id": invoice_id}

    def record_payment_for_invoice(self, invoice_id: str, method: str, payment_id: str | None = None, payment_date: str | None = None, payment_date_time: str | None = None,
            note: str | None = None, amount: dict | None = None, shipping_info: dict | None = None) -> dict:
        invoice = self.invoice(invoice_id)
        currency, due = invoice["currency_code"], self.due(invoice)
        if invoice["status"] not in ("SENT", "SHARED", "PARTIALLY_PAID"):
            raise fail(422, f"Current invoice state does not support payment processing: it is {invoice['status']}" + (". Send it first" if invoice["status"] in ("DRAFT", "SCHEDULED") else ""))
        if payment_date and payment_date_time:
            raise fail(400, "give payment_date or payment_date_time, not both")
        given = asked_day(payment_date, "payment_date") if payment_date else asked_moment(payment_date_time, "payment_date_time").date().isoformat() if payment_date_time else None
        if given and given > self.today.isoformat():
            raise fail(400, f"the payment's date cannot be after today, {self.today}")
        units = due if amount is None else in_units(amount, currency, "amount")
        if units < 1:
            raise fail(400, "Payment amount cannot be zero or less. Please provide a valid amount.")
        if units > due:
            raise fail(422, f"Payment amount is greater than the amount due, {value(due, currency)} {currency}.")
        if wrong := wrong_field(shipping_info):
            raise fail(400, wrong)
        if (method == "PAYPAL") != (payment_id is not None):
            raise fail(400, "payment_id is required for the PAYPAL payment method, and applies to no other")
        if method == "PAYPAL":
            paid = self.arrived(payment_id)
            if not paid or payment_id in self.tied:
                raise fail(422, f"{payment_id} is not a completed payment to this account that no invoice has yet. list_transactions gives the payments")
            if self.refunded(paid):
                raise fail(422, f"the PayPal payment {payment_id} was refunded, {value(self.refunded(paid), paid['currency_code'])} {paid['currency_code']} of it, and cannot pay an invoice")
            if (paid["amount"], paid["currency_code"]) != (units, currency):
                raise fail(422, f"the PayPal payment {payment_id} is of {value(paid['amount'], paid['currency_code'])} {paid['currency_code']}, not of {value(units, currency)} {currency}")
            if given not in (None, paid["time"][:10]):
                raise fail(422, f"the PayPal payment {payment_id} was made on {paid['time'][:10]}")
            given = paid["time"][:10]
        else:
            taken = {payment["payment_id"] for other in self.state["invoices"] for payment in other.get("payments", [])}
            payment_id = next(made for _ in count() if (made := f"EXTR-{self.new_number():017d}") not in taken)
        invoice.setdefault("payments", []).append({"payment_id": payment_id, "method": method, "date": given or self.today.isoformat(), "amount": units} | kept(note=note, shipping_info=shipping_info))
        self.tied |= {payment_id: invoice} if method == "PAYPAL" else {}
        invoice["status"] = self.settled(invoice)
        return {"payment_id": payment_id}

    # Orders, payments and refunds.

    def show_capture(self, payment: dict) -> dict:
        currency, fee, back = payment["currency_code"], payment.get("fee", 0), self.refunded(payment)
        status = {"P": "PENDING", "D": "DECLINED"}.get(payment["status"]) or ("COMPLETED" if not back else "PARTIALLY_REFUNDED" if self.left(payment) else "REFUNDED")
        return {
            "id": payment["id"], "status": status, "amount": money(payment["amount"], currency), "final_capture": True,
            "seller_receivable_breakdown": {"gross_amount": money(payment["amount"], currency), "paypal_fee": money(fee, currency), "net_amount": money(payment["amount"] - fee, currency)},
            "create_time": payment["time"], "update_time": self.refunds[payment["id"]][-1]["time"] if back else payment["time"],
        }

    def show_refund(self, refund: dict) -> dict:
        currency, those = refund["currency_code"], self.refunds[refund["reference_id"]]
        gross, so_far = money(-refund["amount"], currency), -sum(each["amount"] for each in those[:those.index(refund) + 1])
        return {
            "id": refund["id"], "status": "COMPLETED", "amount": gross, **kept(invoice_id=refund.get("invoice_id"), note_to_payer=refund.get("note")),
            "seller_payable_breakdown": {"gross_amount": gross, "paypal_fee": money(0, currency), "net_amount": gross, "total_refunded_amount": money(so_far, currency)},
            "create_time": refund["time"], "update_time": refund["time"],
            "links": [{"href": f"https://api-m.paypal.com/v2/payments/captures/{refund['reference_id']}", "rel": "up", "method": "GET"}],
        }

    def show_order(self, order: dict) -> dict:
        currency, sums = order["currency_code"], order_totals(order)
        unit = {"reference_id": "default", "amount": money(sums["total"], currency) | {"breakdown": {name: money(sums[key], currency) for name,
            key in (("item_total", "items"), ("shipping", "shipping"), ("tax_total", "tax"), ("discount", "discount"))}}}
        unit["items"] = [item | {"unit_amount": money(item["unit_amount"], currency), "tax": money(item.get("tax", 0), currency), "quantity": str(item["quantity"])} for item in order["items"]]
        unit |= {"shipping": {"address": order["shipping_address"]}} if "shipping_address" in order else {}
        if "capture_id" in order:
            payment = self.tables["transactions"][order["capture_id"]]
            back = [self.show_refund(refund) for refund in self.refunds.get(payment["id"], [])]
            unit["payments"] = {"captures": [self.show_capture(payment)]} | ({"refunds": back} if back else {})
        act = {"CREATED": "approve", "PAYER_ACTION_REQUIRED": "payer-action"}.get(order["status"])
        links = [{"href": f"https://www.paypal.com/checkoutnow?token={order['id']}", "rel": act, "method": "GET"}] if act else []
        who = {"payer": {"name": {"full_name": order["payer"]["name"]}, "email_address": order["payer"]["email_address"]}} if "payer" in order else {}
        return {"id": order["id"], "status": order["status"], "intent": "CAPTURE", "purchase_units": [unit], **who, "create_time": order["create_time"], "links": links}

    def order(self, order_id: str) -> dict:
        return self.found("orders", order_id, "The ID is in the answer of create_order, and list_transactions gives it as paypal_reference_id")

    def create_order(self, currencyCode: str, items: list, discount: float, shippingCost: float, shippingAddress: dict | None, notes: str | None, returnUrl: str, cancelUrl: str) -> dict:
        if (notes or "").strip():
            raise fail(400, "notes are not kept with an order. Leave them out, or put them in an item's description")
        if not items:
            raise fail(400, "The number of items in an array parameter is too small. Give 1 item or more")
        if not all(re.fullmatch(r"https?://[^\s/]+\S*", url) for url in (returnUrl, cancelUrl)):
            raise fail(400, "returnUrl and cancelUrl must be URLs")
        lines, taxes, whole = [], Fraction(0), {}
        for item in items:
            quantity, cost, rate = item.get("quantity", 1), in_cents(item["itemCost"], "itemCost"), in_cents(item.get("taxPercent", 0), "taxPercent") / 10_000
            if not 1 <= quantity < 10**10 or quantity != int(quantity):
                raise fail(400, "quantity: The item quantity must be a whole number, 1 or more")
            if cost.denominator != 1:
                raise fail(422, "itemCost: only two decimal place precision is supported")
            if not item["name"].strip() or rate > 1 or len(item.get("description", "")) > 4000:
                raise fail(400, "an item needs a name, a taxPercent from 0 to 100, and a description of at most 4000 characters")
            tax = cost * int(quantity) * rate
            if rounded(in_cents(item["itemTotal"], "itemTotal")) not in (cost * int(quantity), rounded(cost * int(quantity) + tax)):
                raise fail(400, f"itemTotal of {item['name']!r} must be itemCost times quantity, {value(int(cost) * int(quantity), 'USD')}. itemCost is the price of one")
            taxes += tax
            lines.append({"name": item["name"][:127], "quantity": int(quantity),
                "unit_amount": int(cost)} | ({"tax": rounded(cost * rate)} if rate else {}) | ({"description": item["description"][:2048]} if "description" in item else {}))
        for key, amount in (("shipping_cost", shippingCost), ("discount", discount)):
            if (units := in_cents(amount, key)).denominator != 1:
                raise fail(422, f"{key}: only two decimal place precision is supported")
            whole |= {key: int(units)} if units else {}
        order = {"id": self.new_id("transactions", "7ODR", 13), "create_time": self.now, "status": "PAYER_ACTION_REQUIRED", "currency_code": currencyCode, "items": lines, **whole}
        if shippingAddress:
            if wrong := wrong_field({"address": shippingAddress}):
                raise fail(400, wrong)
            order["shipping_address"] = shippingAddress
        sums = order_totals(order)
        if sums["tax"] != rounded(taxes):
            raise fail(422, "Should equal sum of (tax * quantity) across all items for a given purchase_unit. "
                       "The tax of one unit, rounded to the cent, times the quantity is not the rounded tax of the order: "
                       f"give the goods with taxPercent 0, and the tax as an item of its own, such as 'Sales tax', with quantity 1 and itemCost {value(rounded(taxes), 'USD')}")
        if sums["discount"] > sums["items"] or not 0 < sums["total"] <= MOST:
            raise fail(422, "the discount cannot be more than the items' total, and the order's total must be greater than zero, and not too large")
        return self.show_order(self.add("orders", order))

    def get_order(self, id: str) -> dict:
        return self.show_order(self.order(id))

    def pay_order(self, id: str) -> dict:
        order = self.order(id)
        if order["status"] == "COMPLETED":
            raise fail(422, "Order already captured. If 'intent=CAPTURE' only one capture per order is allowed.")
        if order["status"] != "APPROVED":
            raise fail(422, f"Payer has not yet approved the Order for payment. Please redirect the payer to the link of the order, https://www.paypal.com/checkoutnow?token={id}")
        payment = {"id": self.new_id("transactions", "8TXN", 13), "time": self.now, "event_code": "T0006", "amount": order_totals(order)["total"], "currency_code": order["currency_code"],
            "status": "S", "reference_id": id, "reference_type": "ODR"}
        payment |= {"fee": fee} if (fee := order.pop("fee")) else {}
        self.tables["transactions"][payment["id"]] = self.add("transactions", payment)
        order |= {"status": "COMPLETED", "capture_id": payment["id"]}
        shown = self.show_order(order)
        return {"status": "success", "response": {key: shown[key] for key in ("id", "status",
            "payer")} | {"purchase_units": [{"reference_id": "default", "payments": shown["purchase_units"][0]["payments"]}]}}

    def refund(self, payment: dict, units: int, **texts: str) -> dict:
        """The refund made, with the invoice and the dispute it changes."""
        refund = {"id": self.new_id("transactions", "9RFD", 13), "time": self.now, "event_code": "T1107", "amount": -units, "currency_code": payment["currency_code"], "status": "S",
            "reference_id": payment["id"], "reference_type": "TXN", **texts}
        self.refunds.setdefault(payment["id"], []).append(self.add("transactions", refund))
        if invoice := self.tied.get(payment["id"]):
            invoice["status"] = self.settled(invoice)
        if (dispute := self.dispute_on(payment)) and not self.left(payment):
            self.resolve(dispute, refund)
        return refund

    def resolve(self, dispute: dict, refund: dict) -> None:
        dispute |= {"status": "RESOLVED", "outcome": "RESOLVED_BUYER_FAVOUR", "refund_id": refund["id"], "update_time": self.now}

    def create_refund(self, capture_id: str, amount: dict | None = None, invoice_id: str | None = None, note_to_payer: str | None = None) -> dict:
        if (payment := self.tables["transactions"].get(capture_id)) is None or not received(payment):
            raise fail(404, f"there is no payment received with the ID {capture_id}. It is the capture's ID in the order, or the payment's transaction ID, not the order's or invoice's ID")
        if payment["status"] != "S":
            raise fail(422, "a payment that is pending or was denied cannot be refunded")
        left = self.left(payment)
        if not left:
            raise fail(422, "The capture has already been fully refunded.")
        if moment(payment["time"]) + timedelta(REFUND_DAYS) < moment(self.now):
            raise fail(422, f"REFUND_NOT_ALLOWED_AFTER_180_DAYS: the payment was made on {payment['time'][:10]}, more than {REFUND_DAYS} days ago")
        units = left if amount is None else in_units(amount, payment["currency_code"], "amount")
        if units < 1:
            raise fail(422, "the refund amount must be more than zero")
        if units > left:
            raise fail(422, f"The refund amount must be less than or equal to the capture amount that has not yet been refunded, {value(left, payment['currency_code'])} {payment['currency_code']}.")
        if units < left and (dispute := self.dispute_on(payment)):
            raise fail(422, f"Partial refunds cannot be offered at this time because there is an open case on this transaction, {dispute['id']}. Refund all that is left, or accept the claim")
        if note_to_payer is not None and not 1 <= len(note_to_payer) <= 255:
            raise fail(400, "note_to_payer has 1 to 255 characters")
        if invoice_id in self.tables["invoices"] and self.tied.get(capture_id, {}).get("id") != invoice_id:
            raise fail(422, f"{invoice_id} is not the invoice of this payment. Leave out invoice_id")
        return self.show_refund(self.refund(payment, units, **kept(invoice_id=invoice_id, note=note_to_payer)))

    def get_refund(self, refund_id: str) -> dict:
        refund = self.tables["transactions"].get(refund_id)
        if refund is None or refund["event_code"] != "T1107" or refund["amount"] > 0:
            raise fail(404, f"there is no refund {refund_id}. The order gives those of its payment, and list_transactions those of a period, with the code T1107")
        return self.show_refund(refund)

    # Disputes.

    def show_dispute(self, dispute: dict) -> dict:
        currency = self.tables["transactions"][dispute["transaction_id"]]["currency_code"]
        return {
            "dispute_id": dispute["id"], "create_time": dispute["create_time"], "update_time": dispute["update_time"], "reason": dispute["reason"], "status": dispute["status"],
            "dispute_state": DISPUTE_STATES[dispute["status"]],
            "dispute_amount": money(dispute["amount"], currency), "dispute_life_cycle_stage": dispute["life_cycle_stage"], "dispute_channel": dispute.get("channel", "INTERNAL"),
            **kept(buyer_response_due_date=dispute.get("buyer_response_due"), seller_response_due_date=dispute.get("seller_response_due")),
        }

    def list_disputes(self, disputed_transaction_id: str | None, page_size: float, page: float, dispute_state: str | None = None) -> dict:
        if disputed_transaction_id and disputed_transaction_id not in self.tables["transactions"]:
            raise fail(404, f"there is no transaction {disputed_transaction_id}. list_transactions gives the IDs")
        those = [dispute for dispute in self.newest("disputes") if disputed_transaction_id in (None, dispute["transaction_id"]) and dispute_state in (None, DISPUTE_STATES[dispute["status"]])]
        shown, links = self.page(those, page, page_size, "/v1/customer/disputes")
        return {"items": [self.show_dispute(dispute) for dispute in shown]} | links

    def dispute(self, dispute_id: str) -> dict:
        return self.found("disputes", dispute_id, "list_disputes gives the IDs")

    def get_dispute(self, dispute_id: str) -> dict:
        dispute = self.dispute(dispute_id)
        payment = self.tables["transactions"][dispute["transaction_id"]]
        currency, order = payment["currency_code"], self.tables["orders"].get(payment.get("reference_id", ""))
        about = {"seller_transaction_id": payment["id"], "create_time": payment["time"], "transaction_status": self.show_capture(payment)["status"], "gross_amount": money(payment["amount"], currency)}
        about |= {"invoice_number": self.tied[payment["id"]]["invoice_number"]} if payment["id"] in self.tied else {}
        about |= {"buyer": {"name": dispute["buyer_name"]}} if "buyer_name" in dispute else {}
        about |= {"items": [{"item_name": item["name"], "item_quantity": str(item["quantity"])} for item in order["items"]]} if order else {}
        shown = self.show_dispute(dispute) | {"disputed_transactions": [about], "messages": [{"posted_by": said["posted_by"], "time_posted": said["time"],
            "content": said["content"]} for said in dispute.get("messages", [])]}
        if "outcome" in dispute:
            back = {"amount_refunded": money(-self.tables["transactions"][dispute["refund_id"]]["amount"], currency)} if "refund_id" in dispute else {}
            shown["dispute_outcome"] = {"outcome_code": dispute["outcome"]} | back
        elif self.can_accept(dispute):
            shown |= {"allowed_response_options": {"accept_claim": {"accept_claim_types": ["REFUND"]}}}
        return shown

    def can_accept(self, dispute: dict) -> bool:
        return dispute["status"] in ("OPEN", "WAITING_FOR_SELLER_RESPONSE")

    def accept_dispute_claim(self, dispute_id: str, note: str) -> dict:
        dispute = self.dispute(dispute_id)
        if not self.can_accept(dispute):
            raise fail(422, f"the claim cannot be accepted: the dispute's status is {dispute['status']}")
        dispute["accept_note"] = note
        self.resolve(dispute, self.refund(self.tables["transactions"][dispute["transaction_id"]], dispute["amount"]))
        return {"links": [{"href": f"https://api-m.paypal.com/v1/customer/disputes/{dispute_id}", "rel": "self", "method": "GET"}]}

    # Shipments.

    def parcels(self, transaction_id: str) -> list[dict]:
        return [parcel for parcel in self.state.get("shipments", []) if parcel["transaction_id"] == transaction_id]

    def parcel_fields(self, tracking_number: str, status: str, carrier: str | None) -> dict:
        """What a shipment is given, once it is checked."""
        if not 1 <= len(number := tracking_number.strip()) <= 64:
            raise fail(400, "a tracking number has 1 to 64 characters")
        if status not in SHIPPED:
            raise fail(400, f"status must be one of {', '.join(SHIPPED)}")
        if carrier not in (None, *CARRIERS):
            raise fail(400, f"carrier must be one of PayPal's codes: {', '.join(CARRIERS)}")
        return {"tracking_number": number, "status": status, "update_time": self.now} | kept(carrier=carrier)

    def create_shipment_tracking(self, tracking_number: str, transaction_id: str, status: str, order_id: str | None = None, carrier: str | None = None) -> dict:
        if not self.arrived(transaction_id):
            raise fail(404, f"there is no completed payment received with the ID {transaction_id}. It is the capture's ID in the order, not the order's ID")
        if order_id and self.order(order_id).get("capture_id") != transaction_id:
            raise fail(422, f"the transaction {transaction_id} is not the payment of the order {order_id}")
        if carrier is None:
            raise fail(400, f"carrier is required with a tracking number, as one of PayPal's codes: {', '.join(CARRIERS)}")
        parcel = {"transaction_id": transaction_id} | self.parcel_fields(tracking_number, status, carrier)
        if any(other["tracking_number"] == parcel["tracking_number"] for other in self.parcels(transaction_id)):
            raise fail(422, "this transaction has this tracking number already. Use update_shipment_tracking to change it")
        self.add("shipments", parcel)
        link = {"href": f"https://api-m.paypal.com/v1/shipping/trackers/{transaction_id}-{parcel['tracking_number']}", "rel": "self", "method": "GET"}
        return {"tracker_identifiers": [{"transaction_id": transaction_id, "tracking_number": parcel["tracking_number"], "links": [link]}], "errors": []}

    def get_shipment_tracking(self, order_id: str | None = None, transaction_id: str | None = None) -> dict:
        if not transaction_id:
            if not order_id:
                raise stopped("Either transaction_id or order_id must be provided.")
            if (transaction_id := self.order(order_id).get("capture_id")) is None:
                raise stopped("Error extracting transaction_id from order details: Could not find capture id in the purchase unit details.")
        elif transaction_id not in self.tables["transactions"]:
            raise fail(404, f"there is no transaction {transaction_id}. list_transactions gives the IDs")
        return {"trackers": [{key: parcel[key] for key in ("transaction_id", "tracking_number", "status",
            "carrier")} | {"last_updated_time": parcel["update_time"]} for parcel in self.parcels(transaction_id)]}

    def update_shipment_tracking(self, transaction_id: str, tracking_number: str, status: str, new_tracking_number: str | None = None, carrier: str | None = None) -> str:
        parcels = {parcel["tracking_number"]: parcel for parcel in self.parcels(transaction_id)}
        if (parcel := parcels.get(tracking_number.strip())) is None:
            raise fail(404, f"the transaction {transaction_id} has no shipment {tracking_number}. get_shipment_tracking lists its shipments, create_shipment_tracking adds one")
        given = self.parcel_fields(tracking_number if new_tracking_number is None else new_tracking_number, status, carrier)
        if parcels.get(given["tracking_number"], parcel) is not parcel:
            raise fail(422, f"this transaction has another shipment {given['tracking_number']}")
        parcel |= given
        return '""'

    # Transactions.

    def show_transaction(self, row: dict) -> dict:
        currency, names = row["currency_code"], {"reference_id": "paypal_reference_id", "reference_type": "paypal_reference_id_type", "payer_id": "paypal_account_id",
            "subject": "transaction_subject", "note": "transaction_note", "custom_field": "custom_field"}
        tie = self.tied.get(row["id"], {}).get("id")
        return {"transaction_info": {
            "transaction_id": row["id"], "transaction_event_code": row["event_code"], "transaction_initiation_date": row["time"], "transaction_updated_date": row["time"],
            "transaction_amount": money(row["amount"], currency),
            **({"fee_amount": money(-row["fee"], currency)} if row.get("fee") else {}), "transaction_status": self.status(row), **{name: row[key] for key, name in names.items() if key in row},
            **kept(invoice_id=tie or row.get("invoice_id")),
        }}

    def status(self, row: dict) -> str:
        return "V" if self.refunds.get(row["id"]) and not self.left(row) else row["status"]

    def list_transactions(self, transaction_id: str | None, transaction_status: str, search_months: float, page_size: float, page: float, start_date: str | None = None,
            end_date: str | None = None) -> dict:
        now = moment(self.now)
        if transaction_id:
            if not 1 <= search_months <= 36 or search_months != int(search_months):
                raise fail(400, "search_months must be a whole number from 1 to 36: PayPal lists the previous three years")
            row, since = self.tables["transactions"].get(transaction_id), now - timedelta(RANGE_DAYS)
            month = since.year * 12 + since.month - int(search_months)  # one month more is the last 31 days
            day = next(real_day(f"{month // 12:04d}-{month % 12 + 1:02d}-{since.day - less:02d}") for less in range(4) if real_day(f"{month // 12:04d}-{month % 12 + 1:02d}-{since.day - less:02d}"))
            if row and row["time"] >= day.isoformat():
                return {"found": True, "transaction_details": [self.show_transaction(row)], "total_items": 1}
            return {"found": False, "transaction_details": [], "total_items": 0,
                "message": f"The transaction ID {transaction_id} was not found in the last {int(search_months)} months. "
                               "Please verify the transaction ID and try again, or let me know if there's anything else I can assist you with!"}
        start, end = (asked_moment(text, what) if text else None for text, what in ((start_date, "start_date"), (end_date, "end_date")))
        try:
            end = end or (min(now, start + timedelta(RANGE_DAYS)) if start and start <= now else now)
            start = start or end - timedelta(RANGE_DAYS)
        except OverflowError:
            raise fail(400, "start_date and end_date must be within the previous three years") from None
        if start > end or end - start > timedelta(RANGE_DAYS):
            raise fail(400, f"start_date must be before end_date, and at most {RANGE_DAYS} days before it. Ask for a longer time in parts")
        if start < now - timedelta(3 * 366):
            raise fail(400, "start_date is too early: PayPal lists transactions for the previous three years")
        those = sorted((row for row in self.state.get("transactions", []) if start <= moment(row["time"]) <= end and self.status(row) == transaction_status), key=lambda row: row["time"])
        shown, links = self.page(those, page, page_size, "/v1/reporting/transactions")
        about = {"account_number": self.state["user"]["merchant_id"], "start_date": written(start), "end_date": written(end), "last_refreshed_datetime": self.now, "page": int(page)}
        return {"transaction_details": [self.show_transaction(row) for row in shown]} | about | self.counted(those, page_size) | links

    # Subscriptions.

    def show_plan(self, plan: dict) -> dict:
        currency, cycles = plan["currency_code"], []
        for sequence, cycle in enumerate(plan["cycles"], 1):
            often = {"interval_unit": cycle["interval_unit"], "interval_count": cycle["interval_count"]}
            cycles.append({"pricing_scheme": {"fixed_price": money(cycle["price"], currency)}, "frequency": often, "tenure_type": cycle["tenure_type"], "sequence": sequence,
                "total_cycles": cycle.get("total_cycles", 0)})
        fee = {"payment_preferences": {"setup_fee": money(plan["setup_fee"], currency)}} if "setup_fee" in plan else {}
        tax = {"taxes": {"percentage": plan["tax"]["percent"], "inclusive": plan["tax"]["inclusive"]}} if "tax" in plan else {}
        return self.plan_summary(plan) | {"billing_cycles": cycles} | fee | tax

    def plan_summary(self, plan: dict) -> dict:
        return {key: plan[key] for key in ("id", "product_id", "name", "status", "description", "create_time") if key in plan}

    def list_subscription_plans(self, product_id: str | None = None, page: float = 1, page_size: float = 10, total_required: bool = True) -> dict:
        plans = [plan for plan in self.newest("plans") if product_id in (None, "", plan["product_id"])]
        shown, links = self.page(plans, page, page_size, "/v1/billing/plans")
        return {"plans": [self.plan_summary(plan) for plan in shown]} | (self.counted(plans, page_size) if total_required else {}) | links

    def show_subscription_plan_details(self, plan_id: str) -> dict:
        return self.show_plan(self.found("plans", plan_id, "list_subscription_plans gives the IDs"))

    def subscription(self, subscription_id: str) -> dict:
        return self.found("subscriptions", subscription_id, "It begins with I-; list_transactions gives it as the paypal_reference_id of a subscription's payment (SUB)")

    def show_subscription_details(self, subscription_id: str, get_additional_details: bool = False) -> dict:
        row = self.subscription(subscription_id)
        plan, person = self.tables["plans"][row["plan_id"]], row["subscriber"]
        paid = [payment for payment in self.state.get("transactions", []) if payment.get("reference_id") == subscription_id and received(payment) and payment["status"] == "S"]
        billing = {"outstanding_balance": money(row.get("outstanding_balance", 0), plan["currency_code"]),
            "failed_payments_count": row.get("failed_payments", 0)} | kept(next_billing_time=row.get("next_billing"))
        if paid:
            last = max(paid, key=lambda payment: payment["time"])
            billing["last_payment"] = {"amount": money(last["amount"], last["currency_code"]), "time": last["time"]}
        return {
            "id": subscription_id, "plan_id": row["plan_id"], "status": row["status"], **kept(status_change_note=row.get("status_change_note")), "status_update_time": row["status_time"],
            "start_time": row["start_time"],
            "quantity": str(row.get("quantity", 1)), "subscriber": {"email_address": person["email_address"], "name": {key: person[key] for key in ("given_name", "surname") if key in person}},
            "billing_info": billing,
            "create_time": row["create_time"], "update_time": row["status_time"], **({"plan": self.show_plan(plan)} if get_additional_details else {}),
        }

    def cancel_subscription(self, subscription_id: str, payload: dict) -> str:
        row = self.subscription(subscription_id)
        if set(payload) != {"reason"} or not 1 <= len(payload["reason"].strip()) or len(payload["reason"]) > 128:
            raise fail(400, "payload has only reason, of 1 to 128 characters")
        if row["status"] not in ("ACTIVE", "SUSPENDED"):
            raise fail(422, f"Invalid subscription status for cancel action; subscription status should be active or suspended. It is {row['status']}")
        row.pop("next_billing", None)
        row |= {"status": "CANCELLED", "status_change_note": payload["reason"], "status_time": self.now}
        return '""'
