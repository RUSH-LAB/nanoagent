"""Splitwise, through the MCP server of github.com/tarunn2799/splitwise-mcp.

The tools (connector.json, 24 of its 27) are those of https://github.com/tarunn2799/splitwise-mcp at b171aa9 (MIT, see LICENSE), an
unofficial server: Splitwise has no connector of its own. They are listed from its signatures and docstrings as FastMCP 3.4.17 lists
them, without get_notifications, get_currencies and get_comments, whose comments get_expense has. The answers have the fields of
Splitwise's API, whose documentation is github.com/splitwise/api-docs at 7d3490d.

What Splitwise does follows that documentation (API) and its help pages (kb.splitwise.com/..), read on 2026-12-25:

  * a cost has two decimals at most, and a list of shares gives what each person paid and what each owes. An equal split needs a
    group, and the account's owner has then paid it all. Shares given to an update replace all of them (API);
  * a category must be a subcategory, and a currency one of its list: both lists are those its API gives to anyone (API);
  * who is in an expense, or in its group, can see, edit, delete and restore it (groups/can-i-prevent-group-members-..,
    balances-and-expenses/how-can-i-restore-a-deleted-expense);
  * with Simplify Debts a group's debts are rearranged into few payments, each currency for itself, and nobody's total changes
    (balances-and-expenses/what-is-simplify-debts). Currencies are never added together (../how-can-i-manage-a-friendship-..);
  * nobody with a balance other than zero can be removed from a group (API). Deleting a group destroys its expenses, settled or not
    (API), though the tool's description says that all must be settled first;
  * an expense can repeat weekly, every two weeks, monthly or yearly (balances-and-expenses/how-can-i-manage-recurring-expenses).

No connector or documented API call records a payment as such. To settle up, an expense is made that the one who pays has paid and
the other one owes in full: that brings the balances to the same place.

Where neither says, the choice made here is this:

  * cents left over in an equal split go one each to the first members of the group, in its order. All currencies have two decimals;
  * an expense that several people paid is owed to them in the order of the shares. Simplified, those with equal and opposite
    balances are paired first, then the largest debt with the largest credit. A group without Simplify Debts has no
    simplified_debts;
  * a new cost needs new shares with it. An edit, deletion or restoration that would leave somebody no longer in the group with a
    debt is refused;
  * expenses outside a group are those of group 0, with all who have a share as its members. The owner is in each, with friends;
  * get_expenses, where a group_id makes it ignore friend_id (API) and say so in a ``note``, gives the latest date first, the bounds
    included, and deleted expenses too, with deleted_at, as trustxai/splitwise-mcp (6727a7a) finds them. With friend_id: those in
    which both have a share. A date without a time is midnight, one without a zone UTC;
  * who owes one member what another owes them has a balance of zero, and can be removed, also without Simplify Debts;
  * somebody new to an expense outside a group must be a friend; one who was in it before need not be any more;
  * with both user_id and email, the email must be that person's. A balance of zero is not listed. A friend's is what they owe the
    owner, negative the other way round;
  * a repeated expense is not posted during a run, and next_repeat is left out. Dates are from 1970 to 2100;
  * a new person needs a first name, is ``invited`` and becomes a friend. The one who has deleted a friendship can still share a
    group;
  * the matches of the resolve tools: 90 when all words of the query are in the name, from 70, the usual threshold, when one is or
    nearly, and more only when the whole is more alike, up to 100. "Group" and small words such as "the" do not count beside others.
    The list is in {"result": ..}, in the text too;
  * now is midnight UTC at the start of the run's date;
  * pictures, icons, invitation links, reminders and receipts are left out of the answers. The words of most errors are our own.

The data file, all money in whole cents, all times in UTC as 2026-02-02T10:14:09Z:

  * ``user``: {id, first_name, email, default_currency}, the account's owner, and maybe ``last_name``.
  * ``users``: everyone else: {id, first_name}, and maybe ``last_name``, ``email``, ``registration_status`` (confirmed unless given;
    invited, dummy) and ``friend``, false for one who is not a friend of the owner.
  * ``groups``: {id, name, group_type, simplify_by_default, members, updated_at}, the members by their IDs, the owner's too.
  * ``expenses``: {id, description, cost, currency_code, category_id, date, created_at, created_by, shares}, each of ``shares``
    {user_id, paid, owed}. Maybe ``group_id``, ``details``, ``repeat_interval``, ``payment`` (true for money one gave another to
    settle up), ``updated_at`` with ``updated_by``, ``deleted_at`` with ``deleted_by``, ``comments`` {id, user_id, content,
    created_at} and ``former``, the IDs of those who have commented but are no longer in the expense or its group.

Balances are worked out, never given. Only the date of an expense can be after now.
"""

import re
from collections import Counter
from datetime import UTC, datetime
from typing import Any

from apps import SMALL, App, ToolError, has, problem, terms, words

MOST_MONEY = 10**11  # cents
LONGEST_QUERY, THRESHOLD, LARGEST_PAGE = 200, 70, 100
FIRST_YEAR, LAST_YEAR = 1970, 2100
GROUP_TYPES = ("home", "trip", "couple", "other")
INTERVALS = ("never", "weekly", "fortnightly", "monthly", "yearly")
GENERAL = 18  # the category of an expense that has been given none
CATEGORIES = {
    (1, "Utilities"): {48: "Cleaning", 5: "Electricity", 6: "Heat/gas", 11: "Other", 37: "Trash", 8: "TV/Phone/Internet", 7: "Water"},
    (2, "Uncategorized"): {18: "General"},
    (19, "Entertainment"): {20: "Games", 21: "Movies", 22: "Music", 23: "Other", 24: "Sports"},
    (25, "Food and drink"): {13: "Dining out", 12: "Groceries", 38: "Liquor", 26: "Other"},
    (27, "Home"): {39: "Electronics", 16: "Furniture", 14: "Household supplies", 17: "Maintenance", 4: "Mortgage", 28: "Other", 29: "Pets", 3: "Rent", 30: "Services"},
    (31, "Transportation"): {46: "Bicycle", 32: "Bus/train", 15: "Car", 33: "Gas/fuel", 47: "Hotel", 34: "Other", 9: "Parking", 35: "Plane", 36: "Taxi"},
    (40, "Life"): {50: "Childcare", 41: "Clothing", 49: "Education", 42: "Gifts", 10: "Insurance", 43: "Medical expenses", 44: "Other", 45: "Taxes"},
}
SUBCATEGORIES = {key: name for subcategories in CATEGORIES.values() for key, name in subcategories.items()}
CURRENCIES = """
AED AFN ALL AMD ANG AOA ARS AUD AWG AZN BAM BBD BDT BGN BHD BIF BND BOB BRL BTC BTN BWP BYN BYR BZD CAD CDF CHF CLP CMG CNY COP CRC CUC CUP CVE CZK DJF DKK DOP DZD EGP ETB EUR FJD
GBP GEL GHS GMD GNF GTQ GYD HKD HNL HRK HTG HUF IDR ILS INR IQD IRR ISK JMD JOD JPY KES KGS KHR KMF KRW KWD KYD KZT LAK LBP LKR LTL LYD MAD MDL MGA MKD MMK MNT MOP MRU MUR MVR MWK
MXN MYR MZN NAD NGN NIO NOK NPR NZD OMR PAB PEN PGK PHP PKR PLN PYG QAR RON RSD RUB RWF SAR SBD SCR SDG SEK SGD SLE SLL SRD STD STN SYP SZL THB TJS TMT TND TOP TRY TTD TWD TZS UAH
UGX USD UYU UZS VEF VND VUV WST XAF XCD XCG XOF XPF YER ZAR ZMW ZWG ZWL
""".split()
EMAIL = r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$"

FLAG, FILLED = {"type": "boolean"}, {"type": "string", "pattern": r"\S"}
ID, NAME = {"type": "integer", "minimum": 1}, FILLED | {"maxLength": 200}
CENTS = {"type": "integer", "minimum": 0, "maximum": MOST_MONEY}
TIME = {"type": "string", "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}
MAIL = {"type": "string", "pattern": EMAIL}


def shape(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "object", "properties": needed | (maybe or {}), "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


DATA = shape(
    {
        "user": shape({"id": ID, "first_name": NAME, "email": MAIL, "default_currency": {"enum": CURRENCIES}}, {"last_name": NAME}),
        "users": rows({"id": ID, "first_name": NAME}, {"last_name": NAME, "email": MAIL, "registration_status": {"enum": ["confirmed", "invited", "dummy"]}, "friend": FLAG}),
        "groups": rows({"id": ID, "name": NAME, "group_type": {"enum": list(GROUP_TYPES)}, "simplify_by_default": FLAG, "members": {"type": "array", "items": ID}, "updated_at": TIME}),
        "expenses": rows(
            {"id": ID, "description": FILLED, "cost": CENTS | {"minimum": 1}, "currency_code": {"enum": CURRENCIES}, "category_id": {"enum": list(SUBCATEGORIES)}, "date": TIME, "created_at": TIME,
             "created_by": ID, "shares": rows({"user_id": ID, "paid": CENTS, "owed": CENTS})},
            {"group_id": ID, "details": {"type": "string"}, "repeat_interval": {"enum": list(INTERVALS)}, "payment": FLAG, "updated_at": TIME, "updated_by": ID, "deleted_at": TIME, "deleted_by": ID,
             "comments": rows({"id": ID, "user_id": ID, "content": FILLED, "created_at": TIME}), "former": {"type": "array", "items": ID}}),
    },
)


def refuse(message: str) -> ToolError:
    """An error of Splitwise's, in the connector's form."""
    return ToolError(f"Splitwise API error: {message}")


def decimal(cents: int) -> str:
    """An amount as the API writes it: 25.0, 8.99, 414.5."""
    whole, part = divmod(abs(cents), 100)
    return f"{'-' if cents < 0 else ''}{whole}.{f'{part:02}'.removesuffix('0')}"


def in_cents(value: Any, name: str) -> int:
    if isinstance(value, bool) or not re.fullmatch(r"[0-9]+(\.[0-9]{1,2})?", text := str(value)):
        raise ToolError(f'{name} must be a valid number that is not negative, with at most 2 decimals and no sign, comma or currency (e.g. "25.50")')
    whole, _, part = text.partition(".")
    if len(whole.lstrip("0")) > 9:
        raise ToolError(f"{name} must be less than 1000000000")
    return int(whole.lstrip("0") or "0") * 100 + int(part.ljust(2, "0") or "0")


def in_time(text: str, name: str) -> str:
    """A date the agent gives, in UTC."""
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}(T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]+)?(Z|[+-][0-9]{2}:[0-9]{2})?)?", text):
        raise ToolError(f"{name} must be in ISO 8601 format (e.g., 2024-01-15 or 2024-01-15T10:30:00Z)")
    try:
        read = datetime.fromisoformat(re.sub(r"\.[0-9]+", "", text))
        read = read.astimezone(UTC) if read.tzinfo else read.replace(tzinfo=UTC)
    except (ValueError, OverflowError) as error:
        raise ToolError(f"{name} must be a date that exists: {text} does not") from error
    if not FIRST_YEAR <= read.year <= LAST_YEAR:
        raise ToolError(f"{name} must be in the years {FIRST_YEAR} to {LAST_YEAR}")
    return written(read)


def written(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def filled(text: str, name: str) -> str:
    if not text.strip():
        raise ToolError(f"{name} cannot be empty")
    return text


def alike(one: str, other: str) -> float:
    """How alike two texts are, from 0 to 1, by the longest sequence of letters they share: rapidfuzz's ratio."""
    line = [0] * (len(other) + 1)
    for letter in one:
        last = 0
        for at, against in enumerate(other, 1):
            last, line[at] = line[at], last + 1 if letter == against else max(line[at], line[at - 1])
    return 2 * line[-1] / (len(one) + len(other))


def near(term: str, name: str) -> float:
    """How well a name has a word of a query, from 0 to 1: the word itself, the start of one, or one spelled nearly so."""
    if has(term, name, start=True):
        return 1.0 if has(term, name) else 0.95
    said = "".join(words(term))
    likeness = max((alike(said, word) for word in words(name) if min(len(said), len(word)) > 3 and said[0] == word[0]), default=0.0)
    return likeness if likeness >= 0.75 else 0.0


def score(query: str, name: str) -> float:
    """How well a name matches a query, from 0 to 100."""
    said, whole = (" ".join(sorted(words(text))) for text in (query, name))
    if not (asked := terms(query)) or not whole:
        return 0.0
    asked = [term for term in asked if term.casefold() not in SMALL | {"group"}] or asked
    hits = sum(near(term, name) for term in asked)
    return round(max(70 + 20 * hits / len(asked) if hits else 0, 100 * alike(said, whole)), 1)


def repayments(expense: dict) -> list[tuple[int, int, int]]:
    """Who owes whom how much for an expense: those who owe more than they paid, to those who paid more than they owe."""
    return matched([(share["user_id"], share["paid"] - share["owed"]) for share in expense["shares"]])


def is_payment(expense: dict) -> bool:
    return sorted((share["paid"], share["owed"]) for share in expense["shares"]) == [(0, expense["cost"]), (expense["cost"], 0)]


def matched(nets: list[tuple[int, int]]) -> list[tuple[int, int, int]]:
    """Payments that settle these net amounts, whose sum is zero, taken in their order."""
    owing, owed, paid = [[who, -net] for who, net in nets if net < 0], [[who, net] for who, net in nets if net > 0], []
    while owing:
        amount = min(owing[0][1], owed[0][1])
        paid.append((owing[0][0], owed[0][0], amount))
        for side in (owing, owed):
            side[0][1] -= amount
            if not side[0][1]:
                del side[0]
    return paid


def simplified(nets: dict[int, int]) -> list[tuple[int, int, int]]:
    """Few payments that settle these net amounts."""
    left, paid = {who: net for who, net in nets.items() if net}, []
    while left:
        owing, owed = (sorted((who for who in left if (left[who] > 0) == side), key=lambda who: (-abs(left[who]), who)) for side in (False, True))
        one, other = next(((one, other) for one in owing for other in owed if left[one] == -left[other]), (owing[0], owed[0]))
        amount = min(-left[one], left[other])
        paid.append((one, other, amount))
        left[one] += amount
        left[other] -= amount
        left = {who: net for who, net in left.items() if net}
    return paid


class Splitwise(App):
    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """As FastMCP reads them: the digits of a whole number are as good as the number."""
        whole = {name for name, field in tool["inputSchema"]["properties"].items() if {"type": "integer"} in (field.get("anyOf") or [{"type": field.get("type")}])}
        return {name: int(value) if name in whole and isinstance(value, str) and re.fullmatch("-?[0-9]{1,18}", value) else value for name, value in arguments.items()}

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        state, self.now = self.state, datetime.combine(self.today, datetime.min.time(), UTC)
        everyone, self.me = [state["user"], *state["users"]], state["user"]["id"]
        self.people, self.groups = {person["id"]: person for person in everyone}, {group["id"]: group for group in state["groups"]}
        self.expenses = {expense["id"]: expense for expense in state["expenses"]}
        comments = [comment for expense in state["expenses"] for comment in expense.get("comments", [])]
        emails = [person["email"].lower() for person in everyone if "email" in person]
        if len({*emails}) < len(emails) or any(len(found) < len(all_of) for found, all_of in ((self.people, everyone), (self.groups, state["groups"]), (self.expenses, state["expenses"]))):
            raise ValueError("two of users, groups or expenses have the same id, or two users the same email")
        if len({comment["id"] for comment in comments}) < len(comments):
            raise ValueError("comments: two have the same id")
        for group in state["groups"]:
            if len({*group["members"]}) < len(group["members"]) or not {*group["members"]} <= {*self.people}:
                raise ValueError(f"groups {group['id']}: a member is there twice, or is not in users")
            self.past(group, "updated_at")
        for expense in state["expenses"]:
            self.check_expense(expense)
        for group in state["groups"]:
            if gone := self.outsiders(group["id"]):
                raise ValueError(f"groups {group['id']}: {sorted(gone)} have a balance in it and are not members")

    def check_expense(self, expense: dict) -> None:
        """A ValueError when an expense in the state does not agree with itself or names what is not there."""
        where, shares = f"expenses {expense['id']}", expense["shares"]
        involved, by = [share["user_id"] for share in shares], [expense[name] for name in ("created_by", "updated_by", "deleted_by") if name in expense]
        if len({*involved}) < len(involved) or not {*involved, *by, *(comment["user_id"] for comment in expense.get("comments", []))} <= {*self.people}:
            raise ValueError(f"{where}: someone has two shares, or is not in users")
        if not sum(share["paid"] for share in shares) == sum(share["owed"] for share in shares) == expense["cost"]:
            raise ValueError(f"{where}: what is paid and what is owed must each add up to the cost")
        if expense["group_id"] not in self.groups if "group_id" in expense else self.me not in involved:
            raise ValueError(f"{where}: its group is not in groups, or it has none and the owner has no share in it")
        if expense.get("payment") and not is_payment(expense):
            raise ValueError(f"{where}: a payment is paid by one person and owed by one other")
        if any((f"{done}_at" in expense) != (f"{done}_by" in expense) for done in ("updated", "deleted")):
            raise ValueError(f"{where}: updated_at goes with updated_by, and deleted_at with deleted_by")
        if self.strangers(expense) or not {*expense.get("former", [])} <= {*self.people}:
            raise ValueError(f"{where}: a comment is by someone who is not in it, in its group or in former, or former is not of users")
        if expense.get("updated_at", "") > expense.get("deleted_at", "~"):
            raise ValueError(f"{where}: it was updated after it was deleted")
        made = self.past(expense, "created_at")
        if any(self.past(row, name) < made for row, name in [(expense, name) for name in ("updated_at", "deleted_at") if name in expense] + [(comment, "created_at") for comment in expense.get("comments", [])]):
            raise ValueError(f"{where}: something was done to it before it was made")
        if not FIRST_YEAR <= datetime.fromisoformat(expense["date"]).year <= LAST_YEAR:
            raise ValueError(f"{where}: date is not in the years {FIRST_YEAR} to {LAST_YEAR}")

    def past(self, row: dict, name: str) -> datetime:
        """A time in a row: a ValueError for no such time, or one after now."""
        if (read := datetime.fromisoformat(row[name])) > self.now:
            raise ValueError(f"{name} {row[name]} is after the start of the run's date")
        return read

    # What the state says.

    def in_group(self, group_id: int) -> list[dict]:
        """The expenses of a group that count, those of no group being in group 0."""
        return [expense for expense in self.state["expenses"] if expense.get("group_id", 0) == group_id and "deleted_at" not in expense]

    def nets(self, group_id: int) -> dict[str, dict[int, int]]:
        """What each person is owed in a group, less what they owe, by currency."""
        found: dict[str, dict[int, int]] = {}
        for expense in self.in_group(group_id):
            for share in expense["shares"]:
                currency = found.setdefault(expense["currency_code"], {})
                currency[share["user_id"]] = currency.get(share["user_id"], 0) + share["paid"] - share["owed"]
        return found

    def debts(self, group_id: int, simplify: bool) -> list[tuple[int, int, int, str]]:
        """Who owes whom how much of which currency in a group."""
        if simplify:
            return [(*debt, currency) for currency, nets in sorted(self.nets(group_id).items()) for debt in simplified(nets)]
        between: Counter = Counter()
        for expense in self.in_group(group_id):
            for one, other, amount in repayments(expense):
                between[min(one, other), max(one, other), expense["currency_code"]] += amount if one < other else -amount
        return [(one, other, amount, currency) if amount > 0 else (other, one, -amount, currency) for (one, other, currency), amount in sorted(between.items()) if amount]

    def standing(self, group_id: int) -> list[tuple[int, int, int, str]]:
        """The debts of a group as its people see them."""
        return self.debts(group_id, group_id > 0 and self.groups[group_id]["simplify_by_default"])

    def outsiders(self, group_id: int) -> set[int]:
        """Those with a balance in a group who are not its members."""
        return {person for nets in self.nets(group_id).values() for person, net in nets.items() if net} - {*self.groups[group_id]["members"]}

    def strangers(self, expense: dict) -> set[int]:
        """Those who have commented on an expense but are not in it, in its group or in its ``former``."""
        known = {*(share["user_id"] for share in expense["shares"]), *expense.get("former", []), *(self.groups[expense["group_id"]]["members"] if "group_id" in expense else [])}
        return {comment["user_id"] for comment in expense.get("comments", [])} - known

    def remember(self, expense: dict) -> None:
        """Those whom a change has taken out of an expense, kept as the authors of their comments."""
        if gone := self.strangers(expense):
            expense["former"] = [*expense.get("former", []), *sorted(gone)]

    def sees(self, expense: dict) -> bool:
        return self.me in [share["user_id"] for share in expense["shares"]] or "group_id" in expense and self.me in self.groups[expense["group_id"]]["members"]

    def is_friend(self, person: int) -> bool:
        return person != self.me and self.people[person].get("friend", True)

    def named(self, person: int) -> str:
        return " ".join(self.people[person][part] for part in ("first_name", "last_name") if part in self.people[person])

    # Finding what the agent names.

    def group(self, group_id: int) -> dict:
        if self.me not in (found := self.groups.get(group_id, {"members": []}))["members"]:
            raise refuse(f"there is no group {group_id} that you are a member of; get_groups gives the ids")
        return found

    def expense(self, expense_id: int) -> dict:
        if (found := self.expenses.get(expense_id)) is None or not self.sees(found):
            raise refuse(f"there is no expense {expense_id} that you can see; get_expenses gives the ids")
        return found

    def friend(self, person: int) -> dict:
        if person not in self.people or not self.is_friend(person):
            raise refuse(f"user {person} is not a friend of yours; get_friends gives the ids")
        return self.people[person]

    def person(self, user_id: Any, email: Any, first_name: Any, last_name: Any) -> int:
        """The person of this id or email, who is made and invited when the email is new."""
        if user_id is None and email in (None, ""):
            raise ToolError("Either user_id or email must be provided")
        if email not in (None, "") and (not isinstance(email, str) or not re.fullmatch(EMAIL, email)):
            raise ToolError("email must be a valid email address")
        if user_id is not None:
            if not re.fullmatch("[0-9]{1,18}", str(user_id)) or int(user_id) not in self.people:
                raise refuse(f"user {str(user_id)[:50]} is not known to you; get_friends and get_group give the ids")
            if email and self.people[int(user_id)].get("email", "").lower() != email.lower():
                raise refuse(f"{email} is not the email of user {user_id}")
            return int(user_id)
        if (known := next((person["id"] for person in self.people.values() if person.get("email", "").lower() == email.lower()), None)) is not None:
            return known
        names = {name: value.strip() for name, value in (("first_name", first_name), ("last_name", last_name)) if isinstance(value, str) and value.strip()}
        if "first_name" not in names:
            raise refuse(f"no user has the email {email}, and there is no first_name for a new one")
        if any(len(name) > 200 for name in names.values()):
            raise ToolError("first_name and last_name must have 200 characters at most")
        made = {"id": self.new_id()} | names | {"email": email, "registration_status": "invited"}
        self.state["users"].append(made)
        self.people[made["id"]] = made
        return made["id"]

    def people_in(self, users: list[dict], allowed: tuple[str, ...]) -> list[int]:
        """The people a list of users names, each once."""
        found = []
        for at, user in enumerate(users):
            if extra := [key for key in user if key not in allowed]:
                raise refuse(f"users[{at}] has the unknown field {extra[0][:50]!r}; it takes {', '.join(allowed)}")
            found.append(self.person(*(user.get(key) for key in ("user_id", "email", "first_name", "last_name"))))
        if twice := [person for person, times in Counter(found).items() if times > 1]:
            raise refuse(f"users has {self.named(twice[0])} (id {twice[0]}) more than once")
        return found

    # How Splitwise shows it.

    def brief(self, person: int) -> dict:
        found = self.people[person]
        return {"id": person, "first_name": found["first_name"], "last_name": found.get("last_name")}

    def user(self, person: int) -> dict:
        found = self.people[person]
        return self.brief(person) | {"email": found.get("email"), "registration_status": found.get("registration_status", "confirmed")}

    def shown_friend(self, person: int) -> dict:
        """A friend, with what they owe the owner: in all, and in each group both are in."""
        groups, total = [], Counter()
        for group_id in [0, *(group["id"] for group in self.state["groups"] if self.me in group["members"])]:
            between = {currency: amount if one == person else -amount for one, other, amount, currency in self.standing(group_id) if {one, other} == {person, self.me}}
            total.update(between)
            if between or group_id and person in self.groups[group_id]["members"]:
                groups.append({"group_id": group_id, "balance": self.balance(between)})
        return self.user(person) | {"groups": groups, "balance": self.balance(total)}

    def balance(self, amounts: dict[str, int]) -> list[dict]:
        return [{"currency_code": currency, "amount": decimal(amount)} for currency, amount in sorted(amounts.items()) if amount]

    def shown_group(self, group_id: int) -> dict:
        expenses = [expense for expense in self.state["expenses"] if expense.get("group_id", 0) == group_id]
        changed = [expense.get(name, "") for expense in expenses for name in ("created_at", "updated_at", "deleted_at")]
        if group_id:
            group = self.groups[group_id]
            told = {name: group[name] for name in ("id", "name", "group_type")} | {"updated_at": max([group["updated_at"], *changed]), "simplify_by_default": group["simplify_by_default"]}
            members = group["members"]
        else:
            told = {"id": 0, "name": "Non-group expenses", "group_type": "other", "updated_at": max(changed, default=None), "simplify_by_default": False}
            members = [*dict.fromkeys([self.me, *(share["user_id"] for expense in self.in_group(0) for share in expense["shares"])])]
        nets = self.nets(group_id)
        debts = {name: [{"from": one, "to": other, "amount": decimal(amount), "currency_code": currency} for one, other, amount, currency in found]
                 for name, found in (("original_debts", self.debts(group_id, False)), ("simplified_debts", self.debts(group_id, True) if told["simplify_by_default"] else []))}
        return told | {"members": [self.user(person) | {"balance": self.balance({currency: net.get(person, 0) for currency, net in nets.items()})} for person in members]} | debts

    def shown_expense(self, expense: dict) -> dict:
        def by(name: str) -> dict | None:
            return self.brief(expense[name]) if name in expense else None

        interval = expense.get("repeat_interval", "never")
        return {
            "id": expense["id"], "group_id": expense.get("group_id"), "description": expense["description"], "details": expense.get("details"), "payment": expense.get("payment", False),
            "cost": decimal(expense["cost"]), "currency_code": expense["currency_code"], "date": expense["date"], "category": {"id": expense["category_id"], "name": SUBCATEGORIES[expense["category_id"]]},
            "repeats": interval != "never", "repeat_interval": interval,
            "users": [{"user": self.brief(share["user_id"]), "user_id": share["user_id"], "paid_share": decimal(share["paid"]), "owed_share": decimal(share["owed"]), "net_balance": decimal(share["paid"] - share["owed"])}
                      for share in expense["shares"]],
            "repayments": [{"from": one, "to": other, "amount": decimal(amount)} for one, other, amount in repayments(expense)], "comments_count": len(expense.get("comments", [])),
            "created_at": expense["created_at"], "created_by": by("created_by"), "updated_at": expense.get("updated_at", expense["created_at"]), "updated_by": by("updated_by"),
            "deleted_at": expense.get("deleted_at"), "deleted_by": by("deleted_by"),
        }

    def comment(self, expense: dict, comment: dict) -> dict:
        return {"id": comment["id"], "content": comment["content"], "comment_type": "User", "relation_type": "ExpenseComment", "relation_id": expense["id"], "created_at": comment["created_at"], "deleted_at": None,
                "user": self.brief(comment["user_id"])}

    # What changes it.

    def new_id(self) -> int:
        used = {*self.people, *self.groups, *self.expenses, *(comment["id"] for expense in self.state["expenses"] for comment in expense.get("comments", []))}
        while (new := 5_000_000_000 + self.new_number()) in used:
            pass
        return new

    def fields(self, given: dict[str, Any]) -> dict[str, Any]:
        """The fields of an expense that are the same in a new one and an update, checked."""
        kept = {name: value for name, value in given.items() if value is not None}
        if "cost" in kept and not (kept["cost"] and (cents := in_cents(kept["cost"], "cost"))):
            raise ToolError("cost must be a positive number")
        if "cost" in kept:
            kept["cost"] = cents
        if "description" in kept:
            filled(kept["description"], "description")
        if "date" in kept:
            kept["date"] = in_time(kept["date"], "date")
        if "currency_code" in kept and kept["currency_code"] not in CURRENCIES:
            raise ToolError("currency_code must be a 3-letter uppercase code (e.g., USD, EUR, GBP) that Splitwise supports")
        if "category_id" in kept and kept["category_id"] not in SUBCATEGORIES:
            parent = next((f"{name}, which is a parent category: use one of its subcategories, {subcategories}" for (key, name), subcategories in CATEGORIES.items() if key == kept["category_id"]), "not a category")
            raise refuse(f"category_id {kept['category_id']} is {parent}. get_categories gives the ids")
        if "repeat_interval" in kept and kept["repeat_interval"] not in INTERVALS:
            raise ToolError(f"repeat_interval must be one of: {', '.join(INTERVALS)}")
        return kept

    def shares(self, users: list[dict]) -> list[dict]:
        """The shares of an expense as the agent gives them."""
        if not users:
            raise ToolError("users must be a non-empty list")
        for at, user in enumerate(users):
            if missing := [name for name in ("paid_share", "owed_share") if name not in user]:
                raise refuse(f"users[{at}] has no {missing[0]}; each share needs a paid_share and an owed_share, which can be 0")
        people = self.people_in(users, ("user_id", "email", "first_name", "last_name", "paid_share", "owed_share"))
        return [{"user_id": person, "paid": in_cents(user["paid_share"], f"users[{at}].paid_share"), "owed": in_cents(user["owed_share"], f"users[{at}].owed_share")}
                for at, (person, user) in enumerate(zip(people, users, strict=True))]

    def fits(self, expense: dict, before: set[int]) -> None:
        """A refusal of an expense whose shares do not add up, or are of the wrong people, but for those in it ``before``."""
        for name in ("paid", "owed"):
            if (total := sum(share[name] for share in expense["shares"])) != expense["cost"]:
                raise refuse(f"the {name} shares add up to {decimal(total)}, and the cost is {decimal(expense['cost'])}; give users with shares that add up to the cost")
        involved = [share["user_id"] for share in expense["shares"]]
        if "group_id" not in expense and self.me not in involved:
            raise refuse(f"an expense outside a group must include you, user {self.me}, in users")
        for person in involved:
            if person not in before and "group_id" in expense and person not in self.groups[expense["group_id"]]["members"]:
                raise refuse(f"{self.named(person)} (id {person}) is not a member of the group")
            if person not in before and "group_id" not in expense and person != self.me and not self.is_friend(person):
                raise refuse(f"{self.named(person)} (id {person}) is not a friend of yours")

    def leaves_nobody(self, *groups: int | None) -> None:
        """A refusal of a change that leaves a debt with somebody who is no longer in the group."""
        for group_id in filter(None, groups):
            if gone := self.outsiders(group_id):
                raise refuse(f"this would leave {', '.join(self.named(person) for person in sorted(gone))} with a balance in the group {self.groups[group_id]['name']!r}, of which they are no longer a member")

    # The tools: users and expenses.

    def get_current_user(self) -> dict:
        return {"user": self.user(self.me) | {"default_currency": self.state["user"]["default_currency"]}}

    def get_user(self, user_id: int) -> dict:
        if user_id not in self.people:
            raise refuse(f"there is no user {user_id} that you can see; get_friends and get_group give the ids")
        return {"user": self.user(user_id)}

    def create_expense(self, cost: str, description: str, group_id: int, currency_code: str, date: str | None, category_id: int | None, details: str | None, repeat_interval: str | None,
                       users: list[dict] | None, split_equally: bool) -> dict:
        given = self.fields({"description": description, "cost": cost, "currency_code": currency_code, "category_id": category_id, "date": date or None, "details": details, "repeat_interval": repeat_interval})
        members = self.group(group_id)["members"] if group_id else []
        if users:
            shares = self.shares(users)
        elif not split_equally:
            raise refuse("without an equal split, users must give the paid_share and owed_share of each person")
        elif not group_id:
            raise refuse("an equal split needs a group_id. Outside a group, give users with the paid_share and owed_share of each person, you included")
        else:
            each, left = divmod(given["cost"], len(members))
            shares = [{"user_id": person, "paid": given["cost"] if person == self.me else 0, "owed": each + (at < left)} for at, person in enumerate(members)]
        made = {"id": self.new_id(), "category_id": GENERAL, "date": written(self.now)} | given | {"created_at": written(self.now), "created_by": self.me, "shares": shares} | ({"group_id": group_id} if group_id else {})
        self.fits(made, set())
        self.state["expenses"].append(made)
        return {"expenses": [self.shown_expense(made)], "errors": {}}

    def get_expenses(self, group_id: int | None, friend_id: int | None, dated_after: str | None, dated_before: str | None, updated_after: str | None, updated_before: str | None, limit: int, offset: int) -> dict:
        if not 1 <= limit <= LARGEST_PAGE:
            raise ToolError(f"limit must be at least 1 and at most {LARGEST_PAGE}")
        if offset < 0:
            raise ToolError("offset must be at least 0")
        after, before, changed_after, changed_before = (in_time(text, name) if text else None for text, name in (
            (dated_after, "dated_after"), (dated_before, "dated_before"), (updated_after, "updated_after"), (updated_before, "updated_before")))
        found = [expense for expense in self.state["expenses"] if self.sees(expense)]
        if group_id is not None:
            if group_id:
                self.group(group_id)
            found = [expense for expense in found if expense.get("group_id", 0) == group_id]
        elif friend_id is not None:
            self.friend(friend_id)
            found = [expense for expense in found if {friend_id, self.me} <= {share["user_id"] for share in expense["shares"]}]
        found = [expense for expense in found if (after or "") <= expense["date"] <= (before or "~")
                 and (changed_after or "") <= max(expense.get(name, "") for name in ("created_at", "updated_at", "deleted_at")) <= (changed_before or "~")]
        found.sort(key=lambda expense: (expense["date"], expense["created_at"], expense["id"]), reverse=True)
        note = {"note": "friend_id was not used, because group_id was given: these are the group's expenses with anyone"} if group_id is not None and friend_id is not None else {}
        return {"expenses": [self.shown_expense(expense) for expense in found[offset:offset + limit]]} | note

    def get_expense(self, expense_id: int) -> dict:
        expense = self.expense(expense_id)
        return {"expense": self.shown_expense(expense) | {"comments": [self.comment(expense, comment) for comment in expense.get("comments", [])]}}

    def update_expense(self, expense_id: int, cost: str | None, description: str | None, date: str | None, category_id: int | None, currency_code: str | None, group_id: int | None, details: str | None,
                       repeat_interval: str | None, users: list[dict] | None) -> dict:
        expense = self.expense(expense_id)
        if "deleted_at" in expense:
            raise refuse(f"expense {expense_id} has been deleted")
        given = self.fields({"cost": cost, "description": description, "date": date, "category_id": category_id, "currency_code": currency_code, "details": details, "repeat_interval": repeat_interval})
        if not given and group_id is None and users is None:
            raise ToolError("At least one field must be provided to update")
        before, involved = expense.get("group_id"), {share["user_id"] for share in expense["shares"]}
        expense.update(given)
        if users is not None:
            expense["shares"] = self.shares(users)
            if not is_payment(expense):
                expense.pop("payment", None)
        if group_id is not None and (group_id or None) != before:
            involved = set()
            expense.pop("group_id", None)
            expense.update({"group_id": self.group(group_id)["id"]} if group_id else {})
        self.fits(expense, involved)
        self.leaves_nobody(before, expense.get("group_id"))
        self.remember(expense)
        expense.update(updated_at=written(self.now), updated_by=self.me)
        return {"expenses": [self.shown_expense(expense)], "errors": {}}

    def delete_expense(self, expense_id: int) -> dict:
        expense = self.expense(expense_id)
        if "deleted_at" in expense:
            raise refuse(f"expense {expense_id} has been deleted already")
        expense.update(deleted_at=written(self.now), deleted_by=self.me)
        self.leaves_nobody(expense.get("group_id"))
        return {"success": True, "errors": {}}

    def restore_expense(self, expense_id: int) -> dict:
        expense = self.expense(expense_id)
        if "deleted_at" not in expense:
            raise refuse(f"expense {expense_id} is not deleted")
        del expense["deleted_at"], expense["deleted_by"]
        self.leaves_nobody(expense.get("group_id"))
        return {"success": True, "errors": {}}

    # The tools: groups and friends.

    def get_groups(self) -> dict:
        return {"groups": [self.shown_group(group_id) for group_id in [0, *(group["id"] for group in self.state["groups"] if self.me in group["members"])]]}

    def get_group(self, group_id: int) -> dict:
        return {"group": self.shown_group(self.group(group_id)["id"] if group_id else 0)}

    def create_group(self, name: str, group_type: str, simplify_by_default: bool, users: list[dict] | None) -> dict:
        if len(filled(name, "name")) > 200:
            raise ToolError("name must have 200 characters at most")
        if group_type not in GROUP_TYPES:
            raise ToolError(f"group_type must be one of: {', '.join(GROUP_TYPES)}")
        others = self.people_in(users or [], ("user_id", "email", "first_name", "last_name"))
        made = {"id": self.new_id(), "name": name, "group_type": group_type, "simplify_by_default": simplify_by_default, "members": [*dict.fromkeys([self.me, *others])], "updated_at": written(self.now)}
        self.state["groups"].append(made)
        self.groups[made["id"]] = made
        return {"group": self.shown_group(made["id"])}

    def delete_group(self, group_id: int) -> dict:
        if not group_id:
            raise refuse("the non-group expenses cannot be deleted")
        group = self.group(group_id)
        self.state["groups"].remove(group)
        self.state["expenses"] = [expense for expense in self.state["expenses"] if expense.get("group_id") != group_id]
        return {"success": True, "errors": {}}

    def add_user_to_group(self, group_id: int, user_id: int | None, email: str | None, first_name: str | None, last_name: str | None) -> dict:
        group = self.group(group_id)
        person = self.person(user_id, email, first_name, last_name)
        if person in group["members"]:
            raise refuse(f"{self.named(person)} (id {person}) is a member of the group already")
        group["members"].append(person)
        group["updated_at"] = written(self.now)
        return {"success": True, "user": self.user(person), "errors": {}}

    def remove_user_from_group(self, group_id: int, user_id: int) -> dict:
        group = self.group(group_id)
        if user_id not in group["members"]:
            raise refuse(f"user {user_id} is not a member of the group; get_group gives the ids of its members")
        group["members"].remove(user_id)
        if user_id in self.outsiders(group_id):
            raise refuse(f"{self.named(user_id)} has a balance in the group that is not zero")
        for expense in self.state["expenses"]:
            if expense.get("group_id") == group_id:
                self.remember(expense)
        group["updated_at"] = written(self.now)
        return {"success": True, "errors": {}}

    def get_friends(self) -> dict:
        return {"friends": [self.shown_friend(person) for person in self.people if self.is_friend(person)]}

    def get_friend(self, user_id: int) -> dict:
        return {"friend": self.shown_friend(self.friend(user_id)["id"])}

    def create_friend(self, user_email: str, user_first_name: str, user_last_name: str) -> dict:
        known = {*self.people}
        person = self.person(None, user_email, user_first_name, user_last_name)
        if person == self.me:
            raise refuse("that is your own email")
        if person in known and self.is_friend(person):
            raise refuse(f"{self.named(person)} (id {person}) is a friend of yours already")
        self.people[person].pop("friend", None)
        return {"friend": self.shown_friend(person)}

    def delete_friend(self, friend_id: int) -> dict:
        self.friend(friend_id)["friend"] = False
        return {"success": True, "errors": {}}

    # The tools: finding by name.

    def resolve(self, query: str, threshold: int | None, items: list[tuple[str, dict]]) -> dict:
        """The items whose name matches a query, the best first."""
        least = THRESHOLD if threshold is None else threshold
        if not 0 <= least <= 100:
            raise ToolError("threshold must be at least 0 and at most 100")
        if len(filled(query, "query")) > LONGEST_QUERY:
            raise ToolError(f"query must have {LONGEST_QUERY} characters at most")
        found = [(score(query, name), name, item) for name, item in items]
        return {"result": [{"id": item["id"], "name": name, "match_score": points, "additional_info": {key: value for key, value in item.items() if key != "id" and value is not None}}
                           for points, name, item in sorted(found, key=lambda match: -match[0]) if points >= least]}

    def resolve_friend(self, query: str, threshold: int | None) -> dict:
        return self.resolve(query, threshold, [(self.named(friend["id"]), friend) for friend in self.get_friends()["friends"]])

    def resolve_group(self, query: str, threshold: int | None) -> dict:
        return self.resolve(query, threshold, [(group["name"], group) for group in self.get_groups()["groups"]])

    def resolve_category(self, query: str, threshold: int | None) -> dict:
        items = []
        for category in self.get_categories()["categories"]:
            items += [(category["name"], category), *((full := f"{category['name']} - {sub['name']}", sub | {"full_name": full}) for sub in category["subcategories"])]
        return self.resolve(query, threshold, items)

    # The tools: comments and categories.

    def create_comment(self, expense_id: int, content: str) -> dict:
        expense = self.expense(expense_id)
        made = {"id": self.new_id(), "user_id": self.me, "content": filled(content, "content"), "created_at": written(self.now)}
        expense.setdefault("comments", []).append(made)
        return {"comment": self.comment(expense, made)}

    def delete_comment(self, comment_id: int) -> dict:
        expense, comment = next(((expense, comment) for expense in self.state["expenses"] if self.sees(expense) for comment in expense.get("comments", []) if comment["id"] == comment_id), (None, None))
        if comment is None:
            raise refuse(f"there is no comment {comment_id} that you can see; get_expense gives the ids")
        if comment["user_id"] != self.me:
            raise refuse(f"comment {comment_id} is by {self.named(comment['user_id'])}, and you can only delete your own")
        expense["comments"].remove(comment)
        return {"comment": self.comment(expense, comment) | {"deleted_at": written(self.now)}}

    def get_categories(self) -> dict:
        return {"categories": [{"id": key, "name": name, "subcategories": [{"id": sub, "name": called} for sub, called in subcategories.items()]} for (key, name), subcategories in CATEGORIES.items()]}
