"""Venmo, through the MCP server of github.com/jeph/venmo.

The tools (connector.json, 21 of its 25) are those of https://github.com/jeph/venmo at v0.0.31, b659f39 (MIT, see LICENSE), an
unofficial client: Venmo has no connector of its own. They are its snapshot of tools/list, unchanged, without auth_status and the
three for reactions. The answers have the JSON envelope and shapes its skills/venmo-cli/references/json/ documents, without the
client_request_id of a plan, and most errors its words.

What Venmo does follows its own pages, read on 2026-12-25 (help.venmo.com/cs/articles/..., by the number they end in):

  * a payment draws on the balance when that covers all of it, and a bank or card cannot be chosen then; else all of it is charged
    to one bank or card. The one chosen becomes the default (vhel209; User Agreement, Making Payments). So a payment from a card
    leaves an account with two banks without a default bank, and transfer_out cannot choose one any more;
  * sending costs nothing from the balance, a bank or a debit card, and 3% from a credit card. The receiver of a payment marked as
    for goods and services (``protect``) pays 2.99% (venmo.com/resources/our-fees);
  * a payment arrives at once and cannot be cancelled (vhel148), and nobody can pay themselves (vhel149);
  * a note is needed, of 280 characters at most (vhel147);
  * a public payment is seen by anyone, a friends one by the friends of both sides, a private one by the two. Of what the two chose,
    the more restrictive holds. Amounts are seen by the two alone. Only a friend can comment (vhel351);
  * $60,000 a week can be sent (vhel188), and $5,000 at once and $19,999.99 a week moved to a bank (vhel314), by a person whose
    identity is verified. A week is 7 days to the second. Standard transfers are free and take 1 to 3 business days (vhel299).

The connector's README and errors say the rest: a payment or request like one of the last 10 minutes (person, amount and note) is
refused; requests_list filters a page after it is cut; only private requests can be accepted, so the incoming ones in the data must
be.

Where neither says, the choice made here is this:

  * now is midnight UTC at the start of the run's date, so all that a run makes is within the same 10 minutes. A request that was
    cancelled is no longer one to repeat, and accepting a request is never refused as a repetition;
  * dry_run refuses all that the change itself would; the real one learns of the limits and repetitions only by trying;
  * every identity is verified, and every payment settles at once, one from a bank too, which can take days (vhel276);
  * an empty argument that can be left out counts as left out;
  * the visibility in the plan of a payment or a request is the audience it really gets, not the one asked for;
  * one who can comment is also one of the two; only its author can remove a comment. A bank transfer has none. A payment has the
    same ID as its activity, which a real one has not;
  * a person's list of friends is seen by all. A declined request is cancelled, as in the connector's answer;
  * a search finds people by any of its words, in the username or the name, best match first, also when it is a single word, which
    the connector looks up as a username. Phone numbers and emails find nobody;
  * fees are rounded to the nearest cent. Instant transfers have no destination here, since the tool cannot make them. The bank to
    transfer to is the default payment method if that is a bank, or the only one. A transfer is pending for 7 days at most, and
    issued after one at least. The errors for what the connector leaves to Venmo are our own.

The data file, all money in whole cents, all times in UTC as 2026-02-02T10:14:09Z and none after now:

  * ``user``: {id, username, display_name}, the account's owner. IDs are digits. ``balance``, and maybe ``on_hold``.
  * ``payment_methods``: {id, name, type (balance, bank, card), last_four}, exactly one of them the balance, which has no last_four.
    One bank or card can be ``is_default``. A credit card has ``credit`` true, and a name that tells it.
  * ``users``: everyone else: {id, username, display_name}, and maybe ``profile_kind`` (personal unless given; business, charity),
    ``friendship_status`` with the owner (not_friend unless given; friend, request_received, request_sent), ``profile_picture_url``
    and ``default_audience`` (public unless given), which limits who sees what they are paid or asked for.
  * ``friendships``, maybe: the pairs of IDs of those of ``users`` who are friends of each other.
  * ``activity``: the settled payments, also of others: {id, action, actor, target, amount, note, audience, created_at}. For ``pay``
    the actor paid the target; for ``charge`` the target paid what the actor had asked for, maybe in ``request``, the request's ID.
    Maybe ``comments`` {id, author, message, created_at} and ``likes``, the IDs of those who like it; and of the owner's own,
    ``source``, the payment method, ``fee`` and ``protected``.
  * ``requests``: {id, actor, target, amount, note, audience, created_at, status}, the actor asking the target, one of them the
    owner. A settled one has its payment in ``activity``; pending and cancelled ones have none.
  * ``transfers``: {id, amount, destination, status (pending, issued), created_at}, from the balance to a bank of
    ``payment_methods``.

Of two at the same time the later in the list is the newer. The balance is as it is now: nothing in the lists is added to it.
"""

import functools
import json
import re
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from apps import App, ToolError, has, problem, terms, words

A_WEEK = 60_000_00
A_TRANSFER, TRANSFERS_A_WEEK = 5_000_00, 19_999_99
WEEK, REPEATED = timedelta(7), timedelta(minutes=10)
CREDIT_FEE, SELLER_FEE = 300, 299  # hundredths of a percent
LONGEST_NOTE, LONGEST_COMMENT, LARGEST_PAGE = 280, 2000, 50
MOST_MONEY = 10**12  # cents
AUDIENCES = ("private", "friends", "public")  # the most restrictive first
# The exit code of each kind of error, and its code where that is not its kind.
FAILURES = {"usage": ("usage_error", 2), "not_found": ("not_found", 2), "api": ("api_rejected", 1)}

TEXT, FLAG, CENTS = {"type": "string"}, {"type": "boolean"}, {"type": "integer", "minimum": 0, "maximum": MOST_MONEY}
PAID, FILLED, ID = CENTS | {"minimum": 1}, TEXT | {"pattern": r"\S"}, TEXT | {"pattern": "^[0-9]{1,30}$"}
NOTE, USERNAME, FOUR = FILLED | {"maxLength": LONGEST_NOTE}, TEXT | {"pattern": r"^[^@\s][^\s]*$"}, TEXT | {"pattern": "^[0-9]{4}$"}
TIME = TEXT | {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"}


def one(*values: str) -> dict:
    return {"type": "string", "enum": list(values)}


def shape(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "object", "properties": needed | (maybe or {}), "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict | None = None) -> dict:
    return {"type": "array", "items": shape(needed, maybe)}


PERSON = {"id": ID, "username": USERNAME, "display_name": FILLED}
DEAL = {"id": ID, "actor": ID, "target": ID, "amount": PAID, "note": NOTE, "audience": one(*AUDIENCES), "created_at": TIME}
DATA = shape(
    {
        "user": shape(PERSON), "balance": CENTS,
        "payment_methods": rows({"id": ID, "name": FILLED, "type": one("balance", "bank", "card")}, {"last_four": FOUR, "is_default": FLAG, "credit": FLAG}),
        "users": rows(PERSON, {"profile_kind": one("personal", "business", "charity"), "friendship_status": one("friend", "not_friend", "request_received", "request_sent"),
                               "profile_picture_url": FILLED, "default_audience": one(*AUDIENCES)}),
        "activity": rows(DEAL | {"action": one("pay", "charge")}, {
            "comments": rows({"id": ID, "author": ID, "message": FILLED | {"maxLength": LONGEST_COMMENT}, "created_at": TIME}),
            "likes": {"type": "array", "items": ID},
            "request": ID, "source": ID, "fee": CENTS, "protected": FLAG}),
        "requests": rows(DEAL | {"status": one("pending", "settled", "cancelled")}),
        "transfers": rows({"id": ID, "amount": PAID | {"maximum": A_TRANSFER}, "destination": ID, "status": one("pending", "issued"), "created_at": TIME}),
    },
    {"on_hold": CENTS, "friendships": {"type": "array", "items": {"type": "array", "items": ID, "minItems": 2, "maxItems": 2}}},
)


class Refused(Exception):
    """What a command refuses, with the kind of error it is, one of FAILURES."""

    def __init__(self, category: str, message: str) -> None:
        super().__init__(message)
        self.category = category


def command(act: Callable[..., dict]) -> Callable[..., dict]:
    """A tool whose method returns the ``data`` of the connector's envelope, or raises Refused."""
    name = act.__name__.replace("_", ".")

    @functools.wraps(act)
    def tool(self: "Venmo", **arguments: Any) -> dict:
        try:
            return {"command": name, "ok": True, "data": act(self, **arguments)}
        except Refused as error:
            code, exit_code = FAILURES[error.category]
            said = {"code": code, "category": error.category, "message": str(error), "exit_code": exit_code, "outcome": "not_performed"}
            raise ToolError(json.dumps({"command": name, "ok": False, "error": said, "context": None, "partial_result": None}, ensure_ascii=False)) from error

    return tool


def done(plan: dict, dry_run: bool, act: Callable[[], dict]) -> dict:
    """The answer of a command that changes something, which ``act`` does and tells the result of."""
    result = None if dry_run else act()
    return {"outcome": "dry_run" if dry_run else "completed", "performed": not dry_run, "plan": plan | {"automatic_retries": False}, "result": result}


def dollars(cents: int) -> dict:
    return {"amount": f"{cents // 100}.{cents % 100:02}", "currency": "USD"}


def share(cents: int, rate: int) -> int:
    """``rate`` hundredths of a percent of an amount, to the nearest cent."""
    return (cents * rate + 5000) // 10000


def in_cents(amount: str) -> int:
    if not re.fullmatch(r"[0-9]+(\.[0-9]{1,2})?", amount):
        raise Refused("usage", "invalid amount: amount must be a decimal number with at most two fractional digits")
    whole, _, part = amount.partition(".")
    if len(whole.lstrip("0")) > 10:
        raise Refused("usage", "invalid amount: amount is too large")
    if not (cents := int(whole.lstrip("0") or "0") * 100 + int(part.ljust(2, "0") or "0")):
        raise Refused("usage", "invalid amount: amount must be greater than zero")
    return cents


def count(name: str, text: str, least: int, most: int) -> int:
    """A limit or an offset, which are texts."""
    if not re.fullmatch("[0-9]{1,10}", text) or not least <= int(text) <= most:
        raise Refused("usage", f"invalid value {text!r} for {name}: it must be a whole number from {least} to {most}")
    return int(text)


def newest(items: list[dict]) -> list[dict]:
    return sorted(reversed(items), key=lambda item: item["created_at"], reverse=True)


class Venmo(App):
    def normalize_arguments(self, tool: dict[str, Any], arguments: dict[str, Any]) -> dict[str, Any]:
        """As the connector reads them: null is an argument left out, and a number is as good as its text."""
        fields, needed = tool["inputSchema"]["properties"], tool["inputSchema"].get("required", [])
        return {
            name: json.dumps(value) if isinstance(value, int | float) and not isinstance(value, bool) and fields.get(name, {}).get("type") == "string" else value
            for name, value in arguments.items() if value is not None and (value != "" or name in needed)
        }

    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        state, self.now = self.state, datetime.combine(self.today, datetime.min.time(), UTC)
        self.me = state["user"]["id"]
        self.people = {person["id"]: person for person in [state["user"], *state["users"]]}
        self.methods = {method["id"]: method for method in state["payment_methods"]}
        self.requests = {request["id"]: request for request in state["requests"]}
        self.activity = {row["id"]: row for row in [*state["activity"], *state["transfers"]]}
        everyone, comments = [state["user"], *state["users"]], [comment for row in state["activity"] for comment in row.get("comments", [])]
        if len(self.people) < len(everyone) or len({person["username"].lower() for person in everyone}) < len(everyone):
            raise ValueError("user, users: two have the same id or username")
        if len(self.methods) < len(state["payment_methods"]) or len({comment["id"] for comment in comments}) < len(comments):
            raise ValueError("payment_methods, comments: two have the same id")
        if len({*self.activity, *self.requests}) < len([*state["activity"], *state["transfers"], *state["requests"]]):
            raise ValueError("activity, transfers, requests: two have the same id")
        self.check_methods()
        pairs = [tuple(sorted(pair)) for pair in state.get("friendships", [])]
        if len(set(pairs)) < len(pairs) or any(one == other or {one, other} - {*self.people} or self.me in (one, other) for one, other in pairs):
            raise ValueError("friendships: a pair is there twice, or is not of two different users")
        self.pairs = {frozenset(pair) for pair in pairs} | {frozenset((self.me, person["id"])) for person in state["users"] if person.get("friendship_status") == "friend"}
        for row in [*state["activity"], *state["requests"], *state["transfers"], *comments]:
            self.moment(row)
        for row in state["activity"]:
            self.check_payment(row)
        paid = [row["request"] for row in state["activity"] if "request" in row]
        if sorted(paid) != sorted(request["id"] for request in state["requests"] if request["status"] == "settled"):
            raise ValueError("requests: each settled one must be the request of exactly one payment in activity, and no other one of any")
        for row in [*state["activity"], *state["requests"]]:
            if row["audience"] != self.audience(self.people[row["target"]], row["audience"]):
                raise ValueError(f"{row['id']}: its audience is wider than the default_audience of its target")
        for request in state["requests"]:
            parties = (request["actor"], request["target"])
            if parties.count(self.me) != 1 or not {*parties} <= {*self.people} or any(self.kind(person) != "personal" for person in parties):
                raise ValueError(f"requests {request['id']}: it is not between the owner and another personal profile")
            if request["target"] == self.me and request["audience"] != "private":
                raise ValueError(f"requests {request['id']}: an incoming one must be private, or the connector cannot accept it")
        for row in state["transfers"]:
            if self.methods.get(row["destination"], {}).get("type") != "bank":
                raise ValueError(f"transfers {row['id']}: its destination is not a bank of payment_methods")
            if self.now - self.moment(row) > WEEK if row["status"] == "pending" else self.now - self.moment(row) < timedelta(1):
                raise ValueError(f"transfers {row['id']}: it is pending for more than 7 days, or issued in less than one")
        if self.sent_lately() > A_WEEK or self.moved_lately() > TRANSFERS_A_WEEK:
            raise ValueError("activity, transfers: more left the account in the last 7 days than Venmo allows")

    def check_methods(self) -> None:
        methods = self.methods.values()
        if [method["type"] for method in methods].count("balance") != 1 or sum(method.get("is_default", False) for method in methods) > 1:
            raise ValueError("payment_methods: one must be the balance, and one at most the default")
        for method in methods:
            if (method["type"] == "balance") == ("last_four" in method) or method["type"] == "balance" and method.get("is_default") or method["type"] != "card" and "credit" in method:
                raise ValueError(f"payment_methods {method['id']}: the balance has no last_four and is not the default, all others have one, and only a card is a credit card")

    def check_payment(self, row: dict) -> None:
        """A ValueError when a payment in the activity does not agree with itself or names what is not there."""
        where, likes, parties = f"activity {row['id']}", row.get("likes", []), {row["actor"], row["target"]}
        others = {*likes, *(comment["author"] for comment in row.get("comments", []))}
        if len(parties) < 2 or not parties | others <= {*self.people}:
            raise ValueError(f"{where}: it is by or to nobody in users, or to its own sender")
        if len({*likes}) < len(likes) or row["audience"] == "private" and not others <= parties:
            raise ValueError(f"{where}: someone likes it twice, or it is private and someone else has liked it or commented on it")
        if any(self.moment(comment) < self.moment(row) for comment in row.get("comments", [])):
            raise ValueError(f"{where}: a comment is older than the payment")
        own, source = self.payer(row) == self.me, self.methods.get(row.get("source"), {})
        if not own and {"source", "fee", "protected"} & {*row} or "source" in row and not source:
            raise ValueError(f"{where}: source, fee and protected are of the owner's own payments, and source one of payment_methods")
        if "fee" in row and row["fee"] != (share(row["amount"], CREDIT_FEE) if source.get("credit") else 0):
            raise ValueError(f"{where}: the fee is 3% from a credit card, and nothing from another source")
        if "request" in row:
            asked = self.requests.get(row["request"])
            same = ("actor", "target", "amount", "note", "audience")
            if not asked or row["action"] != "charge" or [row[field] for field in same] != [asked[field] for field in same] or self.moment(row) < self.moment(asked):
                raise ValueError(f"{where}: it is not the payment of request {row['request']}")

    def moment(self, row: dict) -> datetime:
        """When a row was made: a ValueError for no such time, or one after now."""
        if (read := datetime.fromisoformat(row["created_at"])) > self.now:
            raise ValueError(f"{row['id']}: created_at is after the start of the run's date")
        return read

    # What the state says.

    def payer(self, row: dict) -> str:
        return row["actor"] if row["action"] == "pay" else row["target"]

    def recent(self, items: list[dict], age: timedelta) -> list[dict]:
        return [item for item in items if self.now - self.moment(item) <= age]

    def sent_lately(self) -> int:
        return sum(row["amount"] for row in self.recent(self.state["activity"], WEEK) if self.payer(row) == self.me)

    def moved_lately(self) -> int:
        return sum(row["amount"] for row in self.recent(self.state["transfers"], WEEK))

    def kind(self, person: str) -> str:
        return self.people[person].get("profile_kind", "personal")

    def friends_of(self, person: str) -> list[dict]:
        ids = {other for pair in self.pairs if person in pair for other in pair} - {person}
        return sorted((self.people[friend] for friend in ids), key=lambda friend: (words(friend["display_name"]), friend["id"]))

    def sees(self, row: dict) -> bool:
        """Whether the owner sees a payment."""
        parties = {row["actor"], row["target"]}
        return self.me in parties or row["audience"] == "public" or row["audience"] == "friends" and self.is_friend(parties)

    def is_friend(self, people: set[str]) -> bool:
        return any(frozenset((self.me, person)) in self.pairs for person in people)

    def personal(self, username: str, refusal: str) -> dict:
        """The person of exactly this username, who has a personal profile."""
        person = self.named(username)
        if self.kind(person["id"]) != "personal":
            raise Refused("usage", refusal)
        return person

    def named(self, username: str) -> dict:
        bare = username.removeprefix("@")
        if not bare or re.search(r"[\s\x00-\x1f\x7f-\x9f]", bare):
            raise Refused("usage", "invalid username: username cannot be empty or contain whitespace or control characters; users_search finds people by name")
        found = next((person for person in self.people.values() if person["username"].lower() == bare.lower()), None)
        if found is None:
            raise Refused("not_found", "no Venmo user has that exact username; users_search finds people by name")
        return found

    def shown_activity(self, activity_id: str) -> dict:
        row = self.activity.get(activity_id)
        if row is None or "actor" in row and not self.sees(row):
            raise Refused("api", "failed to read Venmo activity: Venmo rejected the authenticated activity detail request with HTTP 404; activity_list gives the IDs of activities, requests_list those of requests")
        return row

    def payment(self, activity_id: str) -> dict:
        if "actor" not in (row := self.shown_activity(activity_id)):
            raise Refused("usage", "a bank transfer has no comments; only payments do")
        return row

    # How the connector shows it.

    def account(self) -> dict:
        user = self.state["user"]
        return {"user_id": user["id"], "username": user["username"], "display_name": user["display_name"]}

    def person(self, person_id: str) -> dict:
        person = self.people[person_id]
        status = None if person_id == self.me else person.get("friendship_status", "not_friend")
        return {"user_id": person_id, "username": person["username"], "display_name": person["display_name"], "profile_kind": self.kind(person_id),
                "is_payable": True, "friendship_status": status, "profile_picture_url": person.get("profile_picture_url")}

    def wallet(self) -> dict:
        return {"available": dollars(self.state["balance"]), "on_hold": dollars(self.state.get("on_hold", 0))}

    def method(self, method: dict) -> dict:
        return {"id": method["id"], "name": method["name"], "type": method["type"], "last_four": method.get("last_four"), "is_default": method.get("is_default", False)}

    def bank(self, method: dict) -> dict:
        return {"id": method["id"], "name": method["name"], "asset_name": method["name"], "type": "bank", "last_four": method["last_four"],
                "is_default": method.get("is_default", False), "estimated_completion": "1-3 business days"}

    def in_feed(self, row: dict, whose: str) -> dict:
        """An activity as it is in the list of the person ``whose``."""
        if "actor" not in row:
            told = {"action": "transfer:standard", "direction": "outgoing", "counterparty": self.outside(row), "amount": dollars(row["amount"]), "status": row["status"], "note": None, "audience": "private"}
        else:
            other = row["target"] if row["actor"] == whose else row["actor"]
            told = {"action": row["action"], "direction": "outgoing" if row["actor"] == whose else "incoming", "counterparty": {"kind": "user", "user": self.person(other)},
                    "amount": dollars(row["amount"]) if whose == self.me else None, "status": "settled", "note": row["note"], "audience": row["audience"]}
        return {"id": row["id"], "occurred_at": row["created_at"]} | told

    def outside(self, row: dict) -> dict:
        bank = self.methods[row["destination"]]
        return {"kind": "external", "name": bank["name"], "type": "bank", "last_four": bank["last_four"]}

    def detail(self, row: dict) -> dict:
        """An activity as activity_info shows it."""
        told = self.in_feed(row, self.me)
        direction, counterparty = told.pop("direction"), told.pop("counterparty")
        if "actor" in row:
            parties = {"kind": "payment", "actor": self.person(row["actor"]), "target": self.person(row["target"])}
            told["amount"] = told["amount"] if self.me in (row["actor"], row["target"]) else None
        else:
            parties = {"kind": "relative", "direction": direction, "counterparty": counterparty}
        likes, comments = row.get("likes", []), [self.comment(comment) for comment in self.comments(row)]
        social = {"likes": {"count": len(likes), "items": [self.person(user) for user in likes], "complete": True},
                  "comments": {"count": len(comments), "items": comments, "complete": True},
                  "reactions": {"count": len(likes)}}
        return {"id": told["id"], "occurred_at": told["occurred_at"], "action": told["action"], "parties": parties} | {field: told[field] for field in ("amount", "status", "note", "audience")} | {"social": social}

    def comments(self, row: dict) -> list[dict]:
        return sorted(row.get("comments", []), key=lambda comment: comment["created_at"])

    def comment(self, comment: dict) -> dict:
        return {"id": comment["id"], "author": self.person(comment["author"]), "message": comment["message"], "created_at": comment["created_at"]}

    def request(self, request: dict) -> dict:
        mine = request["actor"] == self.me
        return {"id": request["id"], "action": "charge", "direction": "outgoing" if mine else "incoming", "counterparty": self.person(request["target" if mine else "actor"]),
                "amount": dollars(request["amount"]), "note": request["note"], "audience": request["audience"], "created_at": request["created_at"], "status": request["status"]}

    # What changes it.

    def new_id(self) -> str:
        used = {*self.activity, *self.requests, *(comment["id"] for row in self.state["activity"] for comment in row.get("comments", []))}
        while (new := str(4_200_000_000_000_000_000 + self.new_number())) in used:
            pass
        return new

    def made(self) -> str:
        return self.now.strftime("%Y-%m-%dT%H:%M:%SZ")

    def deal(self, recipient: str, note: str) -> dict:
        """The person to pay or ask, once the note and they are fit for it."""
        person = self.personal(recipient, "the first financial release supports personal Venmo profiles only")
        if person["id"] == self.me:
            raise Refused("api", "Venmo is only for payments between different people; you cannot pay or request money from yourself")
        if not note.strip():
            raise Refused("usage", "invalid note: note must contain non-whitespace text")
        if len(note) > LONGEST_NOTE:
            raise Refused("api", f"Venmo limits a note to {LONGEST_NOTE} characters, and this one has {len(note)}")
        return person

    def repeated(self, rows: list[dict], action: str, target: str, cents: int, note: str) -> None:
        if any((row.get("action", "charge"), row["actor"], row["target"], row["amount"], row["note"]) == (action, self.me, target, cents, note) for row in self.recent(rows, REPEATED)):
            raise Refused("api", "Venmo rejected this payment or request as a duplicate (error code 1360); the same person, amount, and note were used within Venmo's 10-minute "
                                 "duplicate window. Check activity and requests before trying again")

    def audience(self, person: dict, visibility: str) -> str:
        """The more restrictive of what the owner asks for and what the other person has as their default."""
        return min(visibility, person.get("default_audience", "public"), key=AUDIENCES.index)

    def funding(self, cents: int, source: str | None, protect: bool) -> tuple[dict, dict, int]:
        """The payment method that pays, what the plan says of it, and its fee."""
        covered, outside = self.state["balance"] >= cents, [method for method in self.methods.values() if method["type"] != "balance"]
        chosen = self.methods.get(source) if source is not None else None
        if source is not None and chosen is None:
            raise Refused("usage", "the requested payment source is not available for peer payments; pay_options gives the source IDs")
        if chosen and chosen["type"] == "balance" and not covered:
            raise Refused("usage", "the requested Venmo balance source does not cover the full amount")
        if chosen and chosen["type"] != "balance" and covered:
            raise Refused("api", "the Venmo balance covers this payment, and Venmo then always uses it: no bank or card can be chosen")
        if covered:
            method = chosen or next(method for method in self.methods.values() if method["type"] == "balance")
        elif not outside:
            raise Refused("usage", "no peer-payment funding method is available: the balance does not cover the amount, and there is no bank or card")
        elif (method := chosen or next((method for method in outside if method.get("is_default")), outside[0] if len(outside) == 1 else None)) is None:
            raise Refused("usage", "automatic funding selection is ambiguous: multiple eligible payment methods are available and none is the unique default; give the source, an ID from pay_options")
        if self.sent_lately() + cents > A_WEEK:
            raise Refused("api", f"this is over the $60,000.00 that can be sent in 7 days, of which ${dollars(A_WEEK - self.sent_lately())['amount']} is left")
        fee, seller_fee = share(cents, CREDIT_FEE) if method.get("credit") else 0, share(cents, SELLER_FEE)
        external = {"role": "default" if method.get("is_default") else "backup", "fee": {"status": "known", "amount": dollars(fee)}}
        plan = {
            "balance": self.wallet(),
            "funding_source": {"kind": "balance" if covered else "external", "method": self.method(method)} | ({"role": None, "fee": None} if covered else external),
            "funding_source_selection": "explicit" if chosen else "automatic",
            "purchase_protected": protect,
            "purchase_protection_fee": dollars(seller_fee) if protect else None,
            "recipient_proceeds": dollars(cents - seller_fee) if protect else None,
        }
        return method, plan, fee

    def pay(self, method: dict, chosen: bool, fee: int, protect: bool, **row: Any) -> str:
        """The owner's payment, made from a method that they chose or not; its ID."""
        if method["type"] == "balance":
            self.state["balance"] -= row["amount"]
        elif chosen:
            for other in self.methods.values():
                other.pop("is_default", None)
            method["is_default"] = True
        payment = {"id": self.new_id()} | row | {"created_at": self.made(), "source": method["id"], "fee": fee} | ({"protected": True} if protect else {})
        self.state["activity"].append(payment)
        return payment["id"]

    # The tools: the account, the people and the friends.

    @command
    def balance(self) -> dict:
        return {"balance": self.wallet()}

    @command
    def pay_options(self) -> dict:
        return {"payment_methods": [self.method(method) for method in self.methods.values()]}

    @command
    def users_search(self, query: str, limit: str, offset: str) -> dict:
        size, start = count("limit", limit, 1, LARGEST_PAGE), count("offset", offset, 0, 2**32 - 1)
        if query.strip() in ("", "@"):
            raise Refused("usage", "invalid search query: search query must contain non-whitespace text, besides a leading `@`")
        asked, scores = terms(query), {}
        for person in self.state["users"]:
            names = (person["display_name"], person["username"])
            runs = ["".join(words(name)) for name in names]
            score = sum(3 if has(term, *names) else 2 if has(term, *names, start=True) else len(run := "".join(words(term))) > 2 and any(run in joined for joined in runs) for term in asked)
            if score:
                scores[person["id"]] = score + 100 * (query.strip().removeprefix("@").lower() == person["username"].lower()) + 50 * ("".join(words(query)) in runs)
        found = sorted(scores, key=lambda person: (-scores[person], person not in {friend["id"] for friend in self.friends_of(self.me)}, self.people[person]["username"].lower()))
        return {"users": [self.person(person) for person in found[start:start + size]], "next_offset": start + size if len(found) > start + size else None}

    @command
    def users_info(self, username: str) -> dict:
        person = self.named(username)["id"]
        return {"user": self.person(person) | {"friends_count": len(self.friends_of(person))}}

    @command
    def friends_list(self, limit: str, offset: str, user: str | None = None) -> dict:
        size, start = count("limit", limit, 1, LARGEST_PAGE), count("offset", offset, 0, 2**32 - 1)
        whose = self.personal(user, "friend listing currently supports only personal Venmo profiles") if user is not None else self.state["user"]
        friends = self.friends_of(whose["id"])
        subject = None if whose["id"] == self.me else {"user_id": whose["id"], "username": whose["username"]}
        return {"subject": subject, "users": [self.person(friend["id"]) for friend in friends[start:start + size]], "next_offset": start + size if len(friends) > start + size else None}

    @command
    def friends_add(self, username: str, dry_run: bool) -> dict:
        return self.befriend(username, dry_run, {"not_friend": ("send_request", "request_sent"), "request_received": ("accept_request", "friend")})

    @command
    def friends_remove(self, username: str, dry_run: bool) -> dict:
        return self.befriend(username, dry_run, {"friend": ("unfriend", "not_friend"), "request_sent": ("cancel_request", "not_friend")})

    def befriend(self, username: str, dry_run: bool, moves: dict[str, tuple[str, str]]) -> dict:
        """The friendship with a person changed by one of ``moves``: from which status, by what action, to which one."""
        person = self.personal(username, "friendship mutations support personal Venmo profiles only")
        if person["id"] == self.me:
            raise Refused("usage", "friendship cannot be changed for the authenticated account itself")
        status = person.get("friendship_status", "not_friend")
        if status not in moves:
            raise Refused("usage", {"friend": "that Venmo user is already a friend", "request_sent": "a friend request has already been sent to that Venmo user"}.get(
                status, "that Venmo user is not currently a friend and has no outgoing request"))
        action, becomes = moves[status]

        def act() -> dict:
            person["friendship_status"] = becomes
            return {"accepted": True, "action": action}

        return done({"account": self.account(), "target": self.person(person["id"]), "previous_status": status, "action": action}, dry_run, act)

    # The tools: paying and asking.

    @command
    def pay_user(self, recipient: str, amount: str, note: str, visibility: str, protect: bool, dry_run: bool, source: str | None = None) -> dict:
        cents, person = in_cents(amount), self.deal(recipient, note)
        audience = self.audience(person, visibility)
        self.repeated(self.state["activity"], "pay", person["id"], cents, note)
        method, funded, fee = self.funding(cents, source, protect)
        plan = {"account": self.account(), "recipient": self.person(person["id"]), "amount": dollars(cents), "note": note, "visibility": audience,
                "eligibility_fee": dollars(fee)} | funded

        def act() -> dict:
            made = self.pay(method, source is not None, fee, protect, action="pay", actor=self.me, target=person["id"], amount=cents, note=note, audience=audience)
            return {"id": made, "status": "settled", "purchase_protected": protect}

        return done(plan, dry_run, act)

    @command
    def requests_create(self, recipient: str, amount: str, note: str, visibility: str, dry_run: bool) -> dict:
        cents, person = in_cents(amount), self.deal(recipient, note)
        audience = self.audience(person, visibility)
        self.repeated([request for request in self.state["requests"] if request["status"] != "cancelled"], "charge", person["id"], cents, note)
        plan = {"account": self.account(), "recipient": self.person(person["id"]), "amount": dollars(cents), "note": note, "visibility": audience}

        def act() -> dict:
            made = {"id": self.new_id(), "actor": self.me, "target": person["id"], "amount": cents, "note": note, "audience": audience, "created_at": self.made(), "status": "pending"}
            self.state["requests"].append(made)
            return {"id": made["id"], "status": "pending"}

        return done(plan, dry_run, act)

    @command
    def requests_list(self, direction: str, limit: str, before: str | None = None) -> dict:
        page, token = self.page(self.state["requests"], lambda request: request["status"] == "pending", limit, before, "before")
        shown = [self.request(request) for request in page]
        return {"direction": direction, "requests": [request for request in shown if direction in ("all", request["direction"])], "next_before": token}

    def page(self, items: list[dict], listed: Callable[[dict], bool], limit: str, before: str | None, name: str) -> tuple[list[dict], str | None]:
        """A page of those of ``items`` that are listed, newest first, and what continues it: the ID of its last, if more
        follow, which stays good when that one is no longer listed."""
        size, ordered = count("limit", limit, 1, LARGEST_PAGE), newest(items)
        if before is not None:
            if before not in (ids := [item["id"] for item in ordered]):
                raise Refused("usage", f"invalid {name} continuation token: use the one that the page before gave, or leave it out for the newest")
            ordered = ordered[ids.index(before) + 1:]
        found = [item for item in ordered if listed(item)]
        return found[:size], found[size - 1]["id"] if len(found) > size else None

    def open_request(self, request_id: str) -> dict:
        if request_id in self.activity:
            raise Refused("usage", "the selected record is a payment, not a request; activity_info shows it")
        if (request := self.requests.get(request_id)) is None:
            raise Refused("api", "failed to read Venmo request information: Venmo rejected the authenticated request detail request with HTTP 404; requests_list gives the IDs of the pending requests")
        if request["status"] != "pending":
            raise Refused("usage", f"the selected request is not pending or held: it is {request['status']}")
        return request

    @command
    def requests_info(self, request_id: str) -> dict:
        return {"request": self.request(self.open_request(request_id))}

    def incoming(self, request_id: str) -> dict:
        if (request := self.open_request(request_id))["target"] != self.me:
            raise Refused("usage", "the request is not an incoming request addressed to the active account: the account made it itself")
        return request

    @command
    def requests_accept(self, request_id: str, protect: bool, dry_run: bool, source: str | None = None) -> dict:
        request = self.incoming(request_id)
        method, funded, fee = self.funding(request["amount"], source, protect)

        def act() -> dict:
            made = self.pay(method, source is not None, fee, protect, action="charge", request=request_id, **{field: request[field] for field in ("actor", "target", "amount", "note", "audience")})
            request["status"] = "settled"
            return {"request_id": request_id, "payment_id": made, "status": "settled"}

        return done({"account": self.account(), "request": self.request(request)} | funded, dry_run, act)

    @command
    def requests_decline(self, request_id: str, dry_run: bool) -> dict:
        return self.close(self.incoming(request_id), "decline", dry_run)

    @command
    def requests_cancel(self, request_id: str, dry_run: bool) -> dict:
        if (request := self.open_request(request_id))["actor"] != self.me:
            raise Refused("usage", "the request is not an outgoing request made by the active account: it was sent to the account")
        return self.close(request, "cancel", dry_run)

    def close(self, request: dict, action: str, dry_run: bool) -> dict:
        def act() -> dict:
            request["status"] = "cancelled"
            return {"request_id": request["id"], "status": "cancelled", "money_sent": False}

        return done({"account": self.account(), "request": self.request(request), "action": action, "money_sent": False}, dry_run, act)

    # The tools: the activity, its comments and reactions.

    @command
    def activity_list(self, limit: str, before_id: str | None = None, user: str | None = None) -> dict:
        whose = self.personal(user, "activity listing currently supports only personal Venmo profiles") if user is not None else self.state["user"]
        own = whose["id"] == self.me
        rows = [row for row in self.state["activity"] if whose["id"] in (row["actor"], row["target"])] + (self.state["transfers"] if own else [])
        page, token = self.page(rows, lambda row: own or self.sees(row), limit, before_id, "before-id")
        subject = None if own else {"user_id": whose["id"], "username": whose["username"], "kind": "other_personal_user"}
        return {"subject": subject, "activities": [self.in_feed(row, whose["id"]) for row in page], "next_before_id": token}

    @command
    def activity_info(self, activity_id: str) -> dict:
        return {"activity": self.detail(self.shown_activity(activity_id))}

    @command
    def activity_comments_list(self, activity_id: str, limit: str, offset: str) -> dict:
        size, start = count("limit", limit, 1, LARGEST_PAGE), count("offset", offset, 0, 2**32 - 1)
        comments = self.comments(self.shown_activity(activity_id))
        return {"activity_id": activity_id, "comments": [self.comment(comment) for comment in comments[start:start + size]], "total_count": len(comments), "offset": start,
                "next_offset": start + size if len(comments) > start + size else None}

    @command
    def activity_comments_add(self, activity_id: str, message: str, dry_run: bool) -> dict:
        row = self.payment(activity_id)
        if not message.strip():
            raise Refused("usage", "invalid comment: comment must contain non-whitespace text")
        if len(message) > LONGEST_COMMENT:
            raise Refused("usage", f"invalid comment: comment must not exceed {LONGEST_COMMENT} characters")
        if self.me not in (parties := {row["actor"], row["target"]}) and not self.is_friend(parties):
            raise Refused("api", "Venmo lets only friends comment on a payment, and neither side of this one is a friend of the account")
        plan = {"activity": self.detail(row), "action": "add_comment", "message": message, "previous_like_state": "liked" if self.me in row.get("likes", []) else "not_liked"}

        def act() -> dict:
            row.setdefault("comments", []).append({"id": self.new_id(), "author": self.me, "message": message, "created_at": self.made()})
            return {"activity": self.detail(row)}

        return done(plan, dry_run, act)

    @command
    def activity_comments_remove(self, activity_id: str, comment_id: str, dry_run: bool) -> dict:
        row = self.payment(activity_id)
        if (comment := next((comment for comment in row.get("comments", []) if comment["id"] == comment_id), None)) is None:
            raise Refused("not_found", "the activity has no comment with that ID; activity_comments_list gives the IDs")
        if comment["author"] != self.me:
            raise Refused("api", "Venmo rejected the authenticated activity comment removal request with HTTP 403: only the author of a comment can remove it")

        def act() -> dict:
            row["comments"].remove(comment)
            return {"activity": self.detail(row)}

        return done({"activity": self.detail(row), "action": "remove_comment", "comment": self.comment(comment)}, dry_run, act)

    # The tools: the bank.

    @command
    def transfer_options(self) -> dict:
        free = {"minimum_amount": None, "maximum_amount": None, "variable_percentage": None, "has_additional_fields": False}
        banks = [self.bank(method) for method in self.methods.values() if method["type"] == "bank"]
        return {"preferred_out": "standard" if banks else None, "standard": {"eligible_destinations": banks, "fee": free, "estimated_completion": "1-3 business days"},
                "instant": {"eligible_destinations": [], "fee": free, "estimated_completion": "Not available"}}

    @command
    def transfer_out(self, amount: str, speed: str, dry_run: bool) -> dict:
        everything, available = amount == "all", self.state["balance"]
        if everything and not available:
            raise Refused("usage", "there is no positive available Venmo balance to transfer")
        cents = available if everything else in_cents(amount)
        if cents > available:
            raise Refused("usage", f"the requested transfer exceeds the available Venmo balance of ${dollars(available)['amount']}")
        banks = [method for method in self.methods.values() if method["type"] == "bank"]
        if not banks:
            raise Refused("usage", "no standard outbound transfer destination is available: no bank is linked")
        if (bank := next((method for method in banks if method.get("is_default")), banks[0] if len(banks) == 1 else None)) is None:
            raise Refused("usage", "automatic transfer destination selection is ambiguous: multiple standard destinations are available and none is the unique default")
        if cents > A_TRANSFER:
            raise Refused("api", f"one transfer to a bank can be ${dollars(A_TRANSFER)['amount']} at most")
        if self.moved_lately() + cents > TRANSFERS_A_WEEK:
            raise Refused("api", f"this is over the $19999.99 that can be transferred to a bank in 7 days, of which ${dollars(TRANSFERS_A_WEEK - self.moved_lately())['amount']} is left")
        plan = {"account": self.account(), "balance": self.wallet(), "amount_selection": {"kind": "all_available", "amount": None} if everything else {"kind": "exact", "amount": dollars(cents)},
                "amount": dollars(cents), "speed": speed, "destination": self.bank(bank)}

        def act() -> dict:
            made = {"id": self.new_id(), "amount": cents, "destination": bank["id"], "status": "pending", "created_at": self.made()}
            self.state["balance"] -= cents
            self.state["transfers"].append(made)
            return {"id": made["id"], "status": "pending", "requested_at": made["created_at"], "net_amount": dollars(cents), "fee": dollars(0)}

        return done(plan, dry_run, act)
