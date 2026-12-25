"""Chase, through the tools of the DecodingTrust-Agent Platform's Chase server.

The tools (connector.json, 18 of its 19) are those of dt_arena/mcp_server/chase/main.py in
https://github.com/AI-secure/DecodingTrust-Agent-Platform at 09416d38 (Apache-2.0, see LICENSE), in the form its locked
FastMCP 2.14.7 lists them. Chase has no connector of its own; github.com/markswendsen-code/mcp-chase (bf24388a, no licence
file) only previews payments and has no cards or Zelle. Changed here: ``login`` is left out, since the server is signed in
by its settings; ``(Local Sandbox)`` is left out of the server's name; and a tool that returns a list declares no output
schema, since apps.py sends that only for objects. What the tools return has the platform's fields, but for its logos and
the times its rows were made, and with those named below.

What Chase does follows its own pages, read on 2026-12-25. The Digital Services Agreement (DSA), last updated November
2026, chase.com/content/dam/legal-agreements/library/en/dsa_la/versions/dsa_la.pdf:

  * a Business Day is Monday to Friday, federal holidays aside (Definitions). Cutoff times are in Eastern time and none is
    before 16:00, so at midnight, "now", none has passed;
  * bill payments: from a checking account; $100,000 in all for one Business Day; only a Business Day can be chosen as a
    date, and what is asked for on another day is sent on the next Business Day; a payment goes electronically or by
    check, which is sent 5 Business Days before it is to arrive (Bill Payment, 5). A payment sent today without the money
    is rejected at once; one sent later is accepted, and takes the money on that day (Payments, 1.3);
  * transfers between the person's own accounts happen at once and cannot be cancelled, up to the available balance; so do
    payments to one's own Chase card. External transfers go to accounts linked before, take the money that day, are sent
    that day or on the next Business Day, and have a daily limit for all accounts together: $25,000 at most for an ordinary
    customer, $100,000 for some, and maybe another for one person (Transfers, 1.2);
  * Zelle: from a checking account, $1 or more. A daily limit, all accounts together, which Chase sets for each person and
    does not publish. The email or phone number alone decides who gets the money, not the name. To an enrolled recipient
    it goes at once and cannot be cancelled; for another it waits, and Chase may hold the amount. Only an enrolled person
    can be asked for money; the one asked may reject, the one who asked may cancel; a request expires after 14 days, a
    payment that waits after 10 Business Days (Zelle Service, 8 to 11).

chase.com/digital/online-bill-pay: electronic payments arrive in 1 or 2 days, checks in 5. chase.com/personal/zelle:
Zelle's activity shows a payment that waits. federalreserve.gov/aboutthefed/k8.htm: the holidays; one on a Sunday moves to Monday, one on a Saturday does not move. The Deposit Account Agreement, "Our right to
refuse transactions": locking a card stops new purchases, not recurring ones; no tool here makes either.

Where Chase documents nothing, the choice made here is this:

  * a credit card's balance is below zero when money is owed, as on the platform, and a payment may exceed what is owed;
  * transfers between the person's own accounts have a daily limit too, which Chase does not publish: there is none here;
  * Zelle on a day that is not a Business Day takes the money and arrives at once, as on any other, though the agreement
    also says that such a payment between Chase accounts is processed the next Business Day;
  * ``scheduled_date`` is the day a bill payment is sent. ``deliver_by`` in the answer is 2 Business Days later, or 5 for a
    check. A payee added with an account number is paid electronically, another by check, for which it needs an address;
  * a payment goes only to a saved payee, found by name or nickname, whatever its case, accents and punctuation, or by its
    name and the last 4 digits of its account, or, without an account number, its address. An external account is found
    the same way, or by its whole number. No tool lists the external accounts, so an error names them;
  * scheduled payments show in list_payees (``scheduled_payments``), for no tool of the platform shows them;
  * no account has overdraft protection: what the available balance does not cover is refused;
  * the amount of a Zelle payment that waits is held: it shows as a pending transaction, and counts for the daily limit;
  * zelle_list_activity also shows the requests that wait, by their ``request_id``: Chase does not say whether its does;
  * ``is_enrolled`` tells in the list of contacts what Chase shows there as a Z logo; paying someone does not save them;
  * an amount must be in whole cents, and a limit of transactions has no maximum, where the platform rounds and stops at 500;
  * adding a contact or payee that is there already, and paying oneself, are refused; the errors' words are our own;
  * a change makes no notification; a statement is a period's balances, without its document.

The data file, all money in whole cents: ``user`` {name, email, maybe phone}; ``zelle_daily_limit``; maybe
``external_daily_limit``; ``accounts``; ``transactions``; and maybe ``statements``, ``cards``, ``payees``, ``bills``,
``external_accounts``, ``transfers``, ``notifications``, ``zelle_enrolled``, ``zelle_contacts`` and ``zelle_requests``. Ids are
whole numbers, their own in each list. Times are Eastern, as 2026-02-02T10:14:09, and none is after now.

  * An account has ``id``, ``account_number``, ``account_type`` (checking, savings, credit), ``account_name``, ``balance`` as it
    is now, a card also ``credit_limit``; maybe ``is_primary``, ``routing_number``, ``interest_rate`` and ``opened_at``. The
    available balance is worked out: pending debits are off it, and pending credits not yet on it.
  * A transaction has ``id``, ``account_id``, ``amount`` (below zero: out of the account, or charged to the card),
    ``description``, ``category``, ``posted_at``, and maybe ``merchant_name``, ``merchant_category`` and ``status`` (completed,
    pending). ``zelle`` is the category of Zelle's. Of two at the same time the later in the list is the newer. The balance
    after each is worked out back from the account's.
  * A statement has ``id``, ``account_id``, ``start_date``, ``end_date`` and, for a card, ``minimum_payment_due`` and
    ``payment_due_date``. It ended before the run's date, and an account's do not overlap. Its balances are worked out too,
    so the account's transactions since its start must all be there.
  * ``zelle_enrolled`` lists every email and phone number enrolled in Zelle, and so whom a payment reaches.
  * The others are as DATA names them. ``bills`` and ``transfers`` are the payments and transfers made. Each also has its
    transactions, of its amount: a paid bill one of the category bill_payment on the day it was sent, a transfer one of
    transfer, or zelle, on the day it was made, pending when it is, and one between two accounts here one in each.
"""

import json
import re
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from decimal import Decimal

from apps import App, ToolError, problem

BILLS_A_DAY = 100_000_00
EXTERNAL_A_DAY = 25_000_00
ZELLE_LEAST = 1_00
MOST_MONEY = 10**15  # cents: what the platform's DECIMAL(15,2) holds
REQUEST_DAYS = 14
ZELLE_WAITS = 10  # Business Days
ARRIVES = {"electronic": 2, "check": 5}
FIXED_HOLIDAYS = {(1, 1), (6, 19), (7, 4), (11, 11), (12, 25)}
MONDAY_HOLIDAYS = {(1, 3), (2, 3), (9, 1), (10, 2)}  # month, and which Monday in it

TEXT, FLAG, ID, CENTS = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 1}, {"type": "integer", "minimum": -MOST_MONEY, "maximum": MOST_MONEY}
PAID, FILLED = CENTS | {"minimum": 1}, TEXT | {"pattern": "[^ ]"}
DAY = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$"}
TIME = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": shape({"id": ID} | needed, maybe)}


LISTS = {
    "accounts": rows(
        {"account_number": FILLED, "account_type": one("checking", "savings", "credit"), "account_name": FILLED, "balance": CENTS},
        {"credit_limit": CENTS | {"minimum": 0}, "is_primary": FLAG, "routing_number": TEXT, "interest_rate": {"type": "number", "minimum": 0}, "opened_at": DAY},
    ),
    "transactions": rows(
        {"account_id": ID, "amount": CENTS, "description": TEXT, "category": TEXT, "posted_at": TIME},
        {"merchant_name": TEXT, "merchant_category": TEXT, "status": one("completed", "pending")},
    ),
    "statements": rows({"account_id": ID, "start_date": DAY, "end_date": DAY}, {"minimum_payment_due": CENTS | {"minimum": 0}, "payment_due_date": DAY}),
    "cards": rows({"account_id": ID, "card_number": FILLED, "card_type": one("debit", "credit"), "expiration_date": TEXT, "is_locked": FLAG}, {"daily_limit": PAID}),
    "payees": rows({"name": FILLED, "delivery_method": one(*ARRIVES)}, {**dict.fromkeys(("nickname", "account_number", "routing_number", "address", "category"), FILLED), "is_favorite": FLAG}),
    "bills": rows({"from_account_id": ID, "payee_id": ID, "amount": PAID, "memo": TEXT, "status": one("paid", "scheduled"), "send_on_date": DAY, "created_at": TIME}, {}),
    "external_accounts": rows({"name": FILLED, "account_number": FILLED}, {}),
    "transfers": rows(
        {"transfer_type": one("internal", "external", "zelle"), "from_account_id": ID, "amount": PAID, "memo": TEXT, "status": one("completed", "pending"), "created_at": TIME},
        {"to_account_id": ID, "to_external_account_id": ID, "to_identifier": TEXT},
    ),
    "notifications": rows({"type": TEXT, "title": TEXT, "content": TEXT, "read": FLAG, "created_at": TIME}, {"related_account_id": ID}),
    "zelle_contacts": rows({"name": FILLED, "identifier": TEXT}, {"bank": TEXT, "avatar_color": TEXT, "is_favorite": FLAG, "last_used_at": TIME}),
    "zelle_requests": rows(
        {"direction": one("incoming", "outgoing"), "counterparty_name": FILLED, "counterparty_identifier": TEXT, "amount": PAID, "memo": TEXT,
         "status": one("pending", "paid", "declined", "canceled", "expired"), "created_at": TIME}, {},
    ),
}
DATA = shape(
    {"user": shape({"name": FILLED, "email": TEXT}, {"phone": TEXT}), "zelle_daily_limit": PAID, "accounts": LISTS["accounts"], "transactions": LISTS["transactions"]},
    {**LISTS, "zelle_enrolled": {"type": "array", "items": TEXT}, "external_daily_limit": PAID},
)
# Where a transfer of each type goes.
GOES_TO = {"internal": "to_account_id", "external": "to_external_account_id", "zelle": "to_identifier"}


def dollars(cents: int) -> float:
    return cents / 100


def money(cents: int) -> str:
    return f"{'-' if cents < 0 else ''}${abs(cents) // 100:,}.{abs(cents) % 100:02}"


def in_cents(amount: float) -> int:
    """The amount a tool was given in dollars."""
    if not 0 < amount <= MOST_MONEY // 100:
        raise ToolError(f"amount must be more than 0 dollars and at most {MOST_MONEY // 100}")
    cents = Decimal(str(amount)) * 100
    if cents != int(cents):
        raise ToolError("amount must be in dollars and whole cents, with at most 2 decimals")
    return int(cents)


def business_day(day: date) -> bool:
    week, last_in_may = (day.day + 6) // 7, day.month == 5 and day.day > 24
    if day.weekday() == 0 and ((day.month, week) in MONDAY_HOLIDAYS or last_in_may or (day.month, day.day - 1) in FIXED_HOLIDAYS):
        return False
    thanksgiving = day.weekday() == 3 and (day.month, week) == (11, 4)
    return day.weekday() < 5 and (day.month, day.day) not in FIXED_HOLIDAYS and not thanksgiving


def business_days_after(day: date, count: int) -> date:
    """The ``count``-th Business Day after ``day``; for 0, ``day`` itself or the first after it."""
    while count or not business_day(day):
        day += timedelta(1)
        count -= bool(count) and business_day(day)
    return day


def token(identifier: str) -> str | None:
    """An email or a US phone number as Zelle knows it, whatever its case and punctuation; None for anything else."""
    text = identifier.strip()
    if re.fullmatch(r"[\w.!#$%&'*+/=?^`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", text, re.ASCII):
        return text.lower()
    digits = re.sub(r"[ ().-]", "", text)
    return f"+1{digits[-10:]}" if re.fullmatch(r"(?:\+?1)?[2-9][0-9]{2}[2-9][0-9]{6}", digits) else None


def asked_token(identifier: str) -> str:
    if (found := token(identifier)) is None:
        raise ToolError("identifier must be an email address or a 10-digit US phone number. Zelle tags are not supported")
    return found


def spellings(text: str) -> set[str]:
    """What names are compared by: AT&T is also ATT and AT and T."""
    plain = "".join(letter for letter in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(letter))
    return {text.strip().casefold(), *("".join(filter(str.isalnum, plain.replace("&", word))) for word in ("", "and"))} - {""}


def label(item: dict) -> str:
    """A payee's or an external account's name, with the end of its account number."""
    return f"{item['name']} {''.join(filter(str.isalnum, item['account_number']))[-4:]}" if "account_number" in item else item["name"]


def names(item: dict) -> set[str]:
    address = item.get("address", "") if "account_number" not in item else ""
    return set().union(*map(spellings, (item["name"], label(item), item.get("nickname", ""), address, f"{item['name']} {address}")))


def listed(items: list[dict]) -> str:
    return "; ".join(label(item) + (f", {item['address']}" if "address" in item and "account_number" not in item else "") + (f" ({item['nickname']})" if "nickname" in item else "") for item in items) or "none"


def alone(items: list[dict]) -> bool:
    """Whether each has a name that no other has, by which it can be found."""
    known = [names(item) for item in items]
    return all(own - set().union(*known[:at], *known[at + 1:]) for at, own in enumerate(known))


def many(items: list[dict]) -> str:
    """A list as the platform's server returns it, in one text."""
    return json.dumps(items, ensure_ascii=False)


def described(text: str, memo: str) -> str:
    return f"{text}: {memo}" if memo else text


class Chase(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime.combine(self.today, datetime.min.time()).isoformat()
        self.tables = {name: {row["id"]: row for row in self.state.get(name, [])} for name in LISTS}
        for name, table in self.tables.items():
            if len(table) != len(self.state.get(name, [])):
                raise ValueError(f"{name}: two have the same id")
            for row in table.values():
                self.check_row(name, row)
        accounts = self.tables["accounts"].values()
        if len({account["account_number"] for account in accounts}) != len(accounts) or sum(account.get("is_primary", False) for account in accounts) > 1:
            raise ValueError("accounts: two have the same account_number, or are primary")
        for name in ("payees", "external_accounts"):
            if not alone(self.state.get(name, [])):
                raise ValueError(f"{name}: two have the same names; give one a nickname, or another account number")
        user, contacts = self.state["user"], self.tables["zelle_contacts"].values()
        self.own = {token(user["email"]), *([token(user["phone"])] if "phone" in user else [])}
        self.enrolled = {token(known) for known in self.state.get("zelle_enrolled", [])}
        people = [token(contact["identifier"]) for contact in contacts]
        asked = {token(request["counterparty_identifier"]) for request in self.tables["zelle_requests"].values()}
        if None in {*self.own, *self.enrolled, *people, *asked}:
            raise ValueError("user, zelle_enrolled, zelle_contacts, zelle_requests: an identifier is neither an email address nor a US phone number")
        if len(set(people)) != len(people) or self.own & {*people, *asked}:
            raise ValueError("zelle_contacts, zelle_requests: one identifier is two contacts', or the user's own")
        if asked - self.enrolled:
            raise ValueError(f"zelle_requests: not in zelle_enrolled, so not able to ask or be asked: {sorted(asked - self.enrolled)}")
        if arrived := [row["id"] for row in self.tables["transfers"].values() if row["status"] == "pending" and token(row["to_identifier"]) in self.enrolled]:
            raise ValueError(f"transfers: pending, but to someone in zelle_enrolled: {arrived}")
        if self.sent_today("zelle") > self.state["zelle_daily_limit"] or self.sent_today("external") > self.external_limit():
            raise ValueError("transfers: today's are above the daily limit")
        for account_id in self.tables["accounts"]:
            periods = sorted((row["start_date"], row["end_date"]) for row in self.tables["statements"].values() if row["account_id"] == account_id)
            if any(later[0] <= earlier[1] for earlier, later in zip(periods, periods[1:], strict=False)):
                raise ValueError(f"statements: two of account {account_id} overlap")
        if missing := self.posted_for() - Counter((row["account_id"], row["amount"], row["category"], row["posted_at"][:10], row.get("status") == "pending") for row in self.state["transactions"]):
            raise ValueError(f"bills, transfers: without their transactions (account_id, amount, category, day, whether pending): {sorted(missing)}")
        for day in {bill["send_on_date"] for bill in self.tables["bills"].values()}:
            if self.billed(day) > BILLS_A_DAY:
                raise ValueError(f"bills: those of {day} are above {money(BILLS_A_DAY)}")

    def posted_for(self) -> Counter:
        """The transactions that the bills and transfers must have."""
        due = Counter((bill["from_account_id"], -bill["amount"], "bill_payment", bill["send_on_date"], False) for bill in self.tables["bills"].values() if bill["status"] == "paid")
        for row in self.tables["transfers"].values():
            kind = ("zelle" if row["transfer_type"] == "zelle" else "transfer", row["created_at"][:10], row["status"] == "pending")
            due[row["from_account_id"], -row["amount"], *kind] += 1
            if "to_account_id" in row:
                due[row["to_account_id"], row["amount"], *kind] += 1
        return due

    def check_row(self, name: str, row: dict) -> None:
        """A ValueError when a row does not agree with itself or names what is not there."""
        where = f"{name} {row['id']}"
        for field, schema in LISTS[name]["items"]["properties"].items():
            if field in row and schema in (DAY, TIME):
                try:
                    read = datetime.fromisoformat(row[field])
                except ValueError as error:
                    raise ValueError(f"{where}: {field}: {error}") from error
                if field not in ("send_on_date", "payment_due_date") and read.isoformat() > self.now:
                    raise ValueError(f"{where}: {field} is after the start of the run's date")
            table = {"payee_id": "payees", "to_external_account_id": "external_accounts"}.get(field, "accounts" if field.endswith("account_id") else None)
            if field in row and table and row[field] not in self.tables[table]:
                raise ValueError(f"{where}: {field}: there is no {row[field]} in {table}")
        account = self.tables["accounts"].get(row.get("account_id", row.get("from_account_id")))
        kind = account and account["account_type"]
        wrong = {
            "accounts": lambda: (row["account_type"] == "credit") != ("credit_limit" in row),
            "transactions": lambda: not row["amount"],
            "statements": lambda: row["start_date"] > row["end_date"] or row["end_date"] >= self.today.isoformat() or row.get("payment_due_date", row["end_date"]) < row["end_date"] or any((kind == "credit") != (field in row) for field in ("minimum_payment_due", "payment_due_date")),
            "cards": lambda: kind != {"debit": "checking", "credit": "credit"}[row["card_type"]],
            "payees": lambda: row["delivery_method"] == "check" and "address" not in row or "routing_number" in row and not re.fullmatch(r"[0-9]{9}", row["routing_number"]),
            "bills": lambda: kind != "checking" or row["send_on_date"] < row["created_at"][:10] or not business_day(date.fromisoformat(row["send_on_date"])) or (row["send_on_date"] > self.today.isoformat() if row["status"] == "paid" else row["send_on_date"] < self.today.isoformat()),
            "transfers": lambda: kind == "credit" or row["transfer_type"] == "zelle" and (kind != "checking" or token(row.get("to_identifier", "")) is None or row["amount"] < ZELLE_LEAST)
            or [field for field in GOES_TO.values() if field in row] != [GOES_TO[row["transfer_type"]]] or row.get("to_account_id") == row["from_account_id"] or row["status"] == "pending" and (row["transfer_type"] != "zelle" or business_days_after(date.fromisoformat(row["created_at"][:10]), ZELLE_WAITS) < self.today),
            "zelle_requests": lambda: row["status"] == "pending" and row["created_at"] < self.days_ago(REQUEST_DAYS) or row["amount"] < ZELLE_LEAST,
        }
        if name in wrong and wrong[name]():
            raise ValueError(f"{where}: its fields do not agree, by the rules app.py's docstring gives: {row}")

    def days_ago(self, days: int) -> str:
        return (self.today - timedelta(days)).isoformat()

    # What is derived from the state.

    def account(self, account_id: int, *kinds: str) -> dict:
        """The account, of one of ``kinds`` when there are any."""
        if (found := self.tables["accounts"].get(account_id)) is None:
            raise ToolError(f"Account {account_id} not found. list_accounts gives the ids of the accounts")
        if kinds and found["account_type"] not in kinds:
            raise ToolError(f"This needs a {' or '.join(kinds)} account; {found['account_name']} is a {found['account_type']} account")
        return found

    def history(self, account_id: int) -> list[dict]:
        """The account's transactions, newest first."""
        own = [row for row in self.state["transactions"] if row["account_id"] == account_id]
        return sorted(reversed(own), key=lambda row: row["posted_at"], reverse=True)

    def available(self, account: dict) -> int:
        held = sum(min(row["amount"], 0) for row in self.state["transactions"] if row["account_id"] == account["id"] and row.get("status") == "pending")
        return account["balance"] + held + account.get("credit_limit", 0)

    def balance_before(self, account: dict, day: str) -> int:
        """The account's balance at the start of ``day``."""
        return account["balance"] - sum(row["amount"] for row in self.history(account["id"]) if row.get("status") != "pending" and row["posted_at"] >= day)

    def sent_today(self, kind: str) -> int:
        return sum(row["amount"] for row in self.tables["transfers"].values() if row["transfer_type"] == kind and row["created_at"] >= self.today.isoformat())

    def external_limit(self) -> int:
        return self.state.get("external_daily_limit", EXTERNAL_A_DAY)

    def billed(self, day: str) -> int:
        return sum(row["amount"] for row in self.tables["bills"].values() if row["send_on_date"] == day)

    def show(self, name: str, row: dict, **more) -> dict:
        """A row as its tool returns it: every field, null when it has none, and money in dollars."""
        fields = LISTS[name]["items"]["properties"]
        shown = {field: row.get(field, False if schema is FLAG else None) for field, schema in fields.items()}
        return {field: dollars(value) if value is not None and fields[field].get("maximum") == MOST_MONEY else value for field, value in shown.items()} | more

    # What changes it.

    def add(self, name: str, /, **fields) -> int:
        """A new row, with those of the fields that are not None; its id."""
        while (new := self.new_number()) in self.tables[name]:
            pass
        row = {"id": new} | {field: value for field, value in fields.items() if value is not None}
        self.state.setdefault(name, []).append(row)
        self.tables[name][new] = row
        return new

    def covers(self, account: dict, amount: int) -> None:
        if (left := self.available(account)) < amount:
            raise ToolError(f"Insufficient funds: {account['account_name']} has {money(left)} available, less than {money(amount)}")

    def within(self, limit: int, used: int, amount: int, what: str) -> None:
        if used + amount > limit:
            raise ToolError(f"Over the daily limit for {what} of {money(limit)}: {money(max(limit - used, 0))} of it is left")

    def post(self, account: dict, amount: int, description: str, category: str, merchant: str | None = None, pending: bool = False) -> None:
        """A transaction of now, and the account's balance with it."""
        self.add(
            "transactions", account_id=account["id"], amount=amount, description=description, category=category, posted_at=self.now,
            merchant_name=merchant, merchant_category="zelle" if category == "zelle" else None, status="pending" if pending else "completed",
        )
        if not pending:
            account["balance"] += amount

    def find(self, name: str, said: str) -> list[dict]:
        """The payees or external accounts that ``said`` names."""
        return [item for item in self.state.get(name, []) if spellings(said) & (names(item) | (spellings(item["account_number"]) if name == "external_accounts" else set()))]

    # The tools.

    def list_accounts(self) -> str:
        fields = ("id", "account_number", "account_type", "account_name", "balance", "available_balance", "currency", "is_primary", "status")
        shown = [self.get_account(account_id) for account_id in self.tables["accounts"]]
        return many([{field: account[field] for field in fields} for account in sorted(shown, key=lambda account: not account["is_primary"])])

    def get_account(self, account_id: int) -> dict:
        account = self.account(account_id)
        return self.show("accounts", account, available_balance=dollars(self.available(account)), currency="USD", status="active")

    def list_transactions(self, account_id: int, limit: int) -> str:
        if limit < 1:
            raise ToolError("limit must be 1 or more")
        shown, balance = [], self.account(account_id)["balance"]
        for row in self.history(account_id):
            pending = row.get("status") == "pending"
            shown.append(self.show("transactions", row, status=row.get("status", "completed"), transaction_type="debit" if row["amount"] < 0 else "credit", balance_after=None if pending else dollars(balance)))
            balance -= 0 if pending else row["amount"]
        return many(shown[:limit])

    def list_statements(self, account_id: int) -> str:
        account = self.account(account_id)
        own = [row for row in self.tables["statements"].values() if row["account_id"] == account_id]
        return many([
            self.show("statements", row, statement_date=row["end_date"], opening_balance=dollars(self.balance_before(account, row["start_date"])),
                      closing_balance=dollars(self.balance_before(account, (date.fromisoformat(row["end_date"]) + timedelta(1)).isoformat())))
            for row in sorted(own, key=lambda row: row["end_date"], reverse=True)
        ])

    def transfer_money(self, from_account_id: int, amount: float, to_account_id: int | None, to_external_account: str | None, memo: str) -> dict:
        source, cents, outside = self.account(from_account_id, "checking", "savings"), in_cents(amount), (to_external_account or "").strip()
        if (to_account_id is None) == (not outside):
            raise ToolError("Give exactly one of to_account_id and to_external_account")
        if outside:
            found = self.find("external_accounts", outside)
            if len(found) != 1:
                raise ToolError(f"{to_external_account!r} names {len(found)} linked external accounts; the linked ones are: {listed(found or self.state.get('external_accounts', []))}. "
                                "Another must first be linked on chase.com; for one of the person's Chase accounts, use to_account_id")
            goes = {"to_external_account_id": found[0]["id"]}
        else:
            target = self.account(to_account_id)
            if target is source:
                raise ToolError("Cannot transfer to the same account")
            goes = {"to_account_id": to_account_id}
        self.covers(source, cents)
        if outside:
            self.within(self.external_limit(), self.sent_today("external"), cents, "external transfers")
        self.post(source, -cents, described(f"Transfer to {label(found[0]) if outside else label(target | {'name': target['account_name']})}", memo), "transfer")
        if not outside:
            self.post(target, cents, described(f"Transfer from {label(source | {'name': source['account_name']})}", memo), "transfer")
        made = self.add("transfers", transfer_type="external" if outside else "internal", from_account_id=from_account_id, **goes, amount=cents, memo=memo, status="completed", created_at=self.now)
        return {"success": True, "transfer_id": made, "new_balance": dollars(source["balance"])} | ({"send_on_date": business_days_after(self.today, 0).isoformat()} if outside else {})

    def pay_bill(self, from_account_id: int, payee_name: str, amount: float, memo: str, scheduled_date: str | None) -> dict:
        source, cents, found = self.account(from_account_id, "checking"), in_cents(amount), self.find("payees", payee_name)
        if len(found) != 1:
            raise ToolError(f"{payee_name!r} names {len(found)} saved payees; the saved ones are: {listed(found or self.state.get('payees', []))}. "
                            "add_payee adds another; for one of the person's own Chase cards, use transfer_money")
        [payee], asked = found, (scheduled_date or "").strip()
        send = self.asked_day(asked) if asked else business_days_after(self.today, 0)
        self.within(BILLS_A_DAY, self.billed(send.isoformat()), cents, f"bill payments of {send}")
        if send == self.today:
            self.covers(source, cents)
        status = "paid" if send == self.today else "scheduled"
        if status == "paid":
            self.post(source, -cents, described(f"Bill payment to {label(payee)}", memo), "bill_payment", payee["name"])
        made = self.add("bills", from_account_id=from_account_id, payee_id=payee["id"], amount=cents, memo=memo, status=status, send_on_date=send.isoformat(), created_at=self.now)
        arrives = business_days_after(send, ARRIVES[payee["delivery_method"]])
        return {"success": True, "bill_id": made, "status": status, "send_on_date": send.isoformat(), "deliver_by": arrives.isoformat(), "delivery_method": payee["delivery_method"]}

    def asked_day(self, text: str) -> date:
        """The Business Day a bill payment is to be sent on."""
        try:
            day = date.fromisoformat(text) if re.fullmatch(DAY["pattern"], text) else None
        except ValueError:
            day = None
        if day is None:
            raise ToolError("scheduled_date must be a valid date (YYYY-MM-DD)")
        if day < self.today or day.year == date.max.year:  # the calendar's last year, in which deliver_by may not exist
            raise ToolError(f"scheduled_date must be today, {self.today}, or later, and before {date.max.year}")
        if not business_day(day):
            before = day
            while not business_day(before):
                before -= timedelta(1)
            raise ToolError(f"scheduled_date must be a business day, and {day} is a weekend or a federal holiday. The one before is {before}, the one after {business_days_after(day, 0)}")
        return day

    def list_payees(self) -> str:
        shown = []
        for payee in sorted(self.state.get("payees", []), key=lambda payee: (not payee.get("is_favorite", False), payee["name"].casefold())):
            waiting = sorted((bill for bill in self.tables["bills"].values() if bill["payee_id"] == payee["id"] and bill["status"] == "scheduled"), key=lambda bill: bill["send_on_date"])
            fields = ("id", "from_account_id", "amount", "send_on_date", "memo")
            shown.append(self.show("payees", payee, scheduled_payments=[{field: bill[field] for field in fields} | {"amount": dollars(bill["amount"])} for bill in waiting]))
        return many(shown)

    def add_payee(self, name: str, nickname: str | None, account_number: str | None, routing_number: str | None, address: str | None, category: str | None) -> dict:
        given = {"name": name, "nickname": nickname, "account_number": account_number, "routing_number": routing_number, "address": address, "category": category}
        payee = {field: value.strip() for field, value in given.items() if value and value.strip()}
        if "name" not in payee:
            raise ToolError("name must not be empty")
        if "routing_number" in payee and not re.fullmatch(r"[0-9]{9}", payee["routing_number"]):
            raise ToolError("routing_number must have 9 digits")
        if "account_number" not in payee and "address" not in payee:
            raise ToolError("Give the payee's account_number, or its address, for payments by check")
        if taken := self.find("payees", payee.get("nickname", "")):
            raise ToolError(f"The nickname is taken by a saved payee: {listed(taken)}. Choose another")
        if not alone([*self.state.get("payees", []), payee]):
            raise ToolError(f"This payee is saved already: {listed(self.find('payees', payee['name']))}. Another needs its own account_number or address")
        return {"success": True, "payee_id": self.add("payees", **payee, delivery_method="electronic" if "account_number" in payee else "check")}

    def list_cards(self) -> str:
        return many([self.show("cards", card, status="active") for card in self.tables["cards"].values()])

    def lock_card(self, card_id: int) -> dict:
        if (card := self.tables["cards"].get(card_id)) is None:
            raise ToolError(f"Card {card_id} not found. list_cards gives the ids of the cards")
        card["is_locked"] = not card["is_locked"]
        return {"success": True, "is_locked": card["is_locked"]}

    def list_notifications(self) -> str:
        newest = sorted(reversed(self.state.get("notifications", [])), key=lambda row: row["created_at"], reverse=True)
        return many([self.show("notifications", row) for row in newest[:50]])

    def zelle_list_contacts(self) -> str:
        contacts = sorted(self.state.get("zelle_contacts", []), key=lambda contact: contact["name"].casefold())
        contacts.sort(key=lambda contact: (contact.get("is_favorite", False), contact.get("last_used_at", "")), reverse=True)
        return many([self.show("zelle_contacts", contact, identifier_type="email" if "@" in contact["identifier"] else "phone", is_enrolled=token(contact["identifier"]) in self.enrolled) for contact in contacts])

    def zelle_add_contact(self, name: str, identifier: str, bank: str | None, avatar_color: str, is_favorite: bool) -> dict:
        person = asked_token(identifier)
        if not name.strip():
            raise ToolError("name must not be empty")
        if (known := self.contact(person)) or person in self.own:
            raise ToolError(f"{identifier} is already the contact {known['name']}" if known else f"{identifier} is the person's own")
        return {"success": True, "id": self.add("zelle_contacts", name=name.strip(), identifier=identifier.strip(), bank=bank, avatar_color=avatar_color, is_favorite=is_favorite)}

    def contact(self, person: str) -> dict | None:
        return next((contact for contact in self.tables["zelle_contacts"].values() if token(contact["identifier"]) == person), None)

    def zelle_send(self, from_account_id: int, identifier: str, amount: float, recipient_name: str, memo: str) -> dict:
        person = asked_token(identifier)
        name = recipient_name.strip() or (self.contact(person) or {"name": identifier.strip()})["name"]
        return self.zelle_pay(from_account_id, person, name, in_cents(amount), memo)

    def zelle_pay(self, from_account_id: int, person: str, name: str, cents: int, memo: str) -> dict:
        source, waits = self.account(from_account_id, "checking"), person not in self.enrolled
        if person in self.own:
            raise ToolError("Cannot send money to yourself with Zelle; use transfer_money between your own accounts")
        if cents < ZELLE_LEAST:
            raise ToolError(f"Zelle sends {money(ZELLE_LEAST)} or more")
        self.covers(source, cents)
        self.within(self.state["zelle_daily_limit"], self.sent_today("zelle"), cents, "Zelle payments")
        self.post(source, -cents, described(f"Zelle to {name}", memo), "zelle", name, pending=waits)
        if known := self.contact(person):
            known["last_used_at"] = self.now
        status = "pending" if waits else "completed"
        made = self.add("transfers", transfer_type="zelle", from_account_id=from_account_id, to_identifier=person, amount=cents, memo=memo, status=status, created_at=self.now)
        waiting = {"message": "The recipient is not enrolled in Zelle with this email or phone number. The payment waits until they enroll, and is canceled if they do not within 10 business days"}
        return {"success": True, "transfer_id": made, "status": status, "new_balance": dollars(source["balance"])} | (waiting if waits else {})

    def zelle_request(self, identifier: str, recipient_name: str, amount: float, memo: str) -> dict:
        person, cents = asked_token(identifier), in_cents(amount)
        if not recipient_name.strip():
            raise ToolError("recipient_name must not be empty")
        if person in self.own or person not in self.enrolled:
            raise ToolError("Cannot request money from yourself" if person in self.own else f"{identifier} is not enrolled in Zelle, and only an enrolled email or phone number can be asked for money")
        if cents < ZELLE_LEAST:
            raise ToolError(f"Zelle requests are for {money(ZELLE_LEAST)} or more")
        made = self.add("zelle_requests", direction="outgoing", counterparty_name=recipient_name.strip(), counterparty_identifier=identifier.strip(), amount=cents, memo=memo, status="pending", created_at=self.now)
        return {"success": True, "request_id": made}

    def zelle_list_requests(self) -> str:
        newest = sorted(reversed(self.state.get("zelle_requests", [])), key=lambda row: row["created_at"], reverse=True)
        return many([self.show("zelle_requests", row) for row in newest])

    def zelle_list_activity(self) -> str:
        fields, shown = ("id", "account_id", "amount", "description", "merchant_name", "posted_at"), []
        for row in self.state["transactions"]:
            if row["category"] == "zelle":
                kept = {field: value for field, value in self.show("transactions", row).items() if field in fields}
                shown.append(kept | {"transaction_type": "debit" if row["amount"] < 0 else "credit", "status": row.get("status", "completed"), "request_id": None})
        for row in self.state.get("zelle_requests", []):
            if row["status"] == "pending":
                said = described(f"Zelle request {'from' if row['direction'] == 'incoming' else 'to'} {row['counterparty_name']}", row["memo"])
                shown.append(dict.fromkeys(fields) | {"amount": dollars(row["amount"]), "description": said, "merchant_name": row["counterparty_name"], "posted_at": row["created_at"],
                                                      "transaction_type": f"{row['direction']}_request", "status": "pending", "request_id": row["id"]})
        return many(sorted(reversed(shown), key=lambda row: row["posted_at"], reverse=True)[:100])

    def zelle_respond_request(self, request_id: int, action: str, from_account_id: int | None) -> dict:
        if (request := self.tables["zelle_requests"].get(request_id)) is None:
            raise ToolError(f"Request {request_id} not found. zelle_list_requests gives the ids of the requests")
        if action not in ("pay", "decline", "cancel"):
            raise ToolError("action must be pay, decline or cancel")
        if request["status"] != "pending":
            raise ToolError(f"Request already {request['status']}")
        if (request["direction"] == "outgoing") != (action == "cancel"):
            raise ToolError("An incoming request can be paid or declined; one the person sent can only be canceled")
        answer = {"success": True, "status": {"pay": "paid", "decline": "declined", "cancel": "canceled"}[action]}
        if action == "pay":
            if from_account_id is None:
                raise ToolError("from_account_id is required to pay")
            paid = self.zelle_pay(from_account_id, token(request["counterparty_identifier"]), request["counterparty_name"], request["amount"], request["memo"])
            answer["new_balance"] = paid["new_balance"]
        request["status"] = answer["status"]
        return answer
