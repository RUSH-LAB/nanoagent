"""Phone: the contacts, text messages, voice messages and alarms on one person's phone.

What AppWorld's phone app simulates, with a tool list of our own, since no connector covers it. AppWorld publishes its API only encrypted,
which was not decrypted; its paper (arXiv 2407.18901) prints two calls, whose names and arguments are used here without the access token:
search_contacts and show_messages. send_text_message, create_contact and set_alarm have the names and first arguments of phone-mcp
(https://github.com/hao-cyber/phone-mcp, commit bcb3bf969dd32daebda3931320551cff8ad920cd), which can neither list nor switch off an alarm. The
other tools, and every description and answer, are ours, so there is no licence to keep. Left out: calls, group messages, pictures,
timers, snoozing.

The rules from others, read 2026-12-25:

  * setting an alarm like one that is there switches that one on instead (developer.android.com, AlarmClock.ACTION_SET_ALARM);
  * an alarm rings once or repeats on days of the week, and off means all its repeats (Google's Clock help, seen in a search's summary only);
  * a whole number is + and at most 15 digits, the first no 0 (E.164, twilio.com/docs/glossary/what-e164). One without a country code gets the
    user's own (phone-mcp).

The choices made here:

  * a number may be written with spaces, dots, hyphens, slashes and brackets, and 00 for + (or 011 where the code is 1). A 0 right after the country
    code is dropped, but in the countries that keep it, as Italy. In a country with the code 1 the number has 10 digits, the first 2 to 9; 10 with
    the code 7 too. Elsewhere one that has neither + nor 0 before it, and begins with the user's country code or is a contact's with + before it,
    can be read two ways and is refused; any other foreign number without + is taken for one of the user's country. 3 to 6 digits are a short
    number, as banks text from, and are left as they are. Where a country code ends and which countries keep the 0 is from general knowledge, and no
    other prefix than 0 is known (Hungary's 06). No two contacts have the same number;
  * a search of contacts finds any word of a name, email, address or relationship by its beginning, or a number or 4 or more digits of one;
    those with most words first, then most in the name, then whole words, then by name. One of messages looks in the text and the
    contact's name, and keeps those with more than half as many words as the best, by time;
  * a relationship asked for is found with all its words: friend finds best friend too, but those who are just that come first;
  * a message goes to one number, contact or not, and to anyone but the user. It is sent at once and cannot be taken back; nobody answers;
  * an alarm rings on ``date`` once or on ``days``. Without either, a new one rings the next time the clock shows its time. One that is switched on or
    moved, and whose date has passed, does too. At the very start of the run's date 00:00 has passed;
  * an empty optional argument counts as left out.

The data file: ``user``, whose phone it is, with ``country_code``, the digits their own number begins with; and maybe ``contacts``, ``messages`` and
``alarms``. SHAPES below names every field. Ids are whole numbers, and all messages, of either ``kind``, share one series. Numbers are written in
full, as +17135550100. A message's ``phone_number`` is the other person's; ``text`` is what a voice message says. Times are the phone's own, as
2026-02-10T09:15:00, and now is midnight at the start of the run's date. An alarm that is on has no date in the past.
"""

import contextlib
import re
import unicodedata
from datetime import date, datetime, time, timedelta
from typing import Any

from apps import App, ToolError, has, hits, problem, terms, words

DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
STRING, FILLED, COUNT = {"type": "string"}, {"type": "string", "pattern": r"\S"}, {"type": "integer", "minimum": 1}
NUMBER = STRING | {"pattern": "^([+][1-9][0-9]{6,14}|[0-9]{3,6})$"}
# Where a country code ends; and those whose numbers keep a 0 after it.
COUNTRY, KEEPS_0 = re.compile("1|7|2[07]|3[0-469]|4[013-9]|5[1-8]|6[0-6]|8[1246]|9[0-58]|[2-9][0-9]{2}"), ("39", "225", "241", "242", "378")
TIME, DATE = STRING | {"pattern": "^20[0-9]{2}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}$"}, STRING | {"pattern": "^20[0-9]{2}-[0-9]{2}-[0-9]{2}$"}


def row(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


def rows(needed: dict, maybe: dict) -> dict:
    return {"type": "array", "items": row({"id": COUNT} | needed, maybe)}


SHAPES = {
    "contacts": rows({"name": FILLED, "phone_number": NUMBER}, {"email": FILLED, "relationships": {"type": "array", "items": FILLED, "minItems": 1}, "address": FILLED}),
    "messages": rows({"kind": STRING | {"enum": ["text", "voice"]}, "direction": STRING | {"enum": ["received", "sent"]}, "phone_number": NUMBER, "text": FILLED, "time": TIME}, {}),
    "alarms": rows(
        {"hour": {"type": "integer", "minimum": 0, "maximum": 23}, "minute": {"type": "integer", "minimum": 0, "maximum": 59}, "enabled": {"type": "boolean"}},
        {"label": FILLED, "days": {"type": "array", "items": STRING | {"enum": list(DAYS)}, "minItems": 1}, "date": DATE},
    ),
}
DATA = row({"user": row({"name": FILLED, "phone_number": NUMBER, "country_code": STRING | {"pattern": "^[1-9][0-9]{0,2}$"}}, {})}, SHAPES)


def visible(text: str, what: str) -> str:
    """The text without the spaces around it, if it shows anything: not only characters without a shape."""
    if all(char.isspace() or char in "\u115f\u1160\u2800\u3164\uffa0" or unicodedata.category(char) in ("Cc", "Cf") for char in text):
        raise ToolError(f"The {what} is empty")
    return text.strip()


class Phone(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now, self.user = datetime.combine(self.today, time()), self.state["user"]
        # The highest id there ever was: that of a deleted thing is not given again.
        self.highest = {name: max(getattr(self, "highest", {}).get(name, 0), *(item["id"] for item in self.state.get(name, [])), 0) for name in SHAPES}
        for name in SHAPES:
            if len({item["id"] for item in self.state.get(name, [])}) != len(self.state.get(name, [])):
                raise ValueError(f"{name}: an id is there twice")
        if self.user["phone_number"][0] != "+" or COUNTRY.match(self.user["phone_number"], 1)[0] != self.user["country_code"]:
            raise ValueError("user: phone_number must begin with + and country_code")
        self.contacts = {contact["phone_number"]: contact for contact in self.state.get("contacts", [])}
        if len(self.contacts) != len(self.state.get("contacts", [])):
            raise ValueError("contacts: two have the same phone_number")
        own = {"name": self.user["name"], "phone_number": self.user["phone_number"]}
        for kept in (own, *({field: value for field, value in contact.items() if field != "id"} for contact in self.contacts.values())):
            try:
                same = self.details(kept) == kept
            except ToolError as wrong:
                raise ValueError(f"{kept['name']!r}: {wrong}") from None
            if not same or kept is not own and kept["phone_number"] == own["phone_number"]:
                raise ValueError(f"{kept['name']!r}: must be written as the phone keeps it, each relationship once, and no contact has the user's own number")
        for message in self.state.get("messages", []):
            if datetime.fromisoformat(message["time"]) > self.now or message["phone_number"] == self.user["phone_number"]:
                raise ValueError(f"messages: {message['id']}: is after the start of the run's date, or with the user's own number")
        for alarm in self.state.get("alarms", []):
            if ("days" in alarm) == ("date" in alarm) or alarm.get("days", []) != [day for day in DAYS if day in alarm.get("days", [])]:
                raise ValueError(f"alarms: {alarm['id']}: has either days, each once and from Monday on, or a date")
            if "date" in alarm and self.moment(alarm) <= self.now and alarm["enabled"]:
                raise ValueError(f"alarms: {alarm['id']}: is on, but its date and time have passed")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        return {key: value for key, value in arguments.items() if value not in (None, "", []) or key in tool["inputSchema"].get("required", [])}

    def number(self, written: str) -> str:
        """A phone number in full."""
        digits, code = re.sub(r"[\s().\u2010-\u2013/-]", "", written), self.user["country_code"]
        if not re.fullmatch("[+]?[0-9]+", digits):
            raise ToolError(f"{written!r} is not a phone number: write it as {self.user['phone_number']}. search_contacts finds a person's number")
        if len(digits) > 6 and digits[0] != "+":
            abroad = "011" if code == "1" and digits.startswith("011") else "00"
            if digits.startswith(abroad):
                digits = "+" + digits.removeprefix(abroad)
            elif code == "1":
                digits = "+1" + (digits[1:] if len(digits) == 11 and digits[0] == "1" else digits)
            elif digits.startswith(code) or "+" + digits in self.contacts:
                raise ToolError(f"{written!r} can be read two ways: write it with + if it begins with a country code, else with + and {code} before it")
            else:
                digits = f"+{code}{digits}"
        if (land := COUNTRY.match(digits, 1)) and digits[0] == "+" and land[0] not in KEEPS_0 and digits[land.end():].startswith("0"):
            digits = digits[:land.end()] + digits[land.end() + 1:]
        if digits[:2] in ("+1", "+7") and not re.fullmatch("[+](1[2-9]|7[0-9])[0-9]{9}", digits) or not re.fullmatch(NUMBER["pattern"][1:-1], digits):
            raise ToolError(f"{written!r} does not have the right digits for a phone number: write it with + and the country code, as {self.user['phone_number']}")
        return digits

    def find(self, name: str, key: int, tool: str) -> dict:
        found = next((item for item in self.state.get(name, []) if item["id"] == key), None)
        if found is None:
            raise ToolError(f"There is no {name[:-1]} with the id {key}: {tool} shows the ids")
        return found

    @staticmethod
    def page(name: str, items: list, index: int, limit: int) -> dict:
        if index and index * limit >= len(items):
            raise ToolError(f"There is no page {index}: there are {len(items)} {name} in all, {limit} a page, and the first page is 0")
        return {"total": len(items), "page_index": index, "more_pages": (index + 1) * limit < len(items), name: items[index * limit:(index + 1) * limit]}

    def show_profile(self) -> dict:
        return {"name": self.user["name"], "phone_number": self.user["phone_number"]}

    # Contacts.

    def search_contacts(self, query: str = "", relationship: str = "", page_index: int = 0, page_limit: int = 20) -> dict:
        contacts = self.state.get("contacts", [])
        if relationship:
            contacts = [contact for contact in contacts if any(all(has(word, kind) for word in terms(relationship)) for kind in contact.get("relationships", []))]
        full, digits = None, ""
        if re.fullmatch(r"[\s().+0-9\u2010-\u2013/-]*[0-9][\s().+0-9\u2010-\u2013/-]*", query, re.ASCII):
            digits = re.sub("[^0-9]", "", query)
            with contextlib.suppress(ToolError):
                full = self.number(query)
        found = []
        for contact in contacts:
            name, kinds = contact["name"], contact.get("relationships", [])
            score, named = hits(query, name, contact.get("email", ""), contact.get("address", ""), *kinds, start=True), hits(query, name, start=True)
            if not query or score or contact["phone_number"] == full or len(digits) > 3 and any(part in contact["phone_number"] for part in (digits, digits.lstrip("0")) if len(part) > 2):
                other = words(relationship) not in map(words, kinds)
                found.append((other, -score, -named, -hits(query, name), name.casefold(), contact["id"], contact))
        answer = self.page("contacts", [contact for *_, contact in sorted(found, key=lambda each: each[:-1])], page_index, page_limit)
        known = sorted({kind for contact in self.state.get("contacts", []) for kind in contact.get("relationships", [])})
        return answer | ({"relationships_in_use": known} if relationship and not contacts else {})

    def details(self, given: dict) -> dict:
        """The fields of a contact, as they are kept."""
        kept = {}
        for field, value in given.items():
            if field == "phone_number":
                value = self.number(value)
            elif field == "relationships":
                value = list(dict.fromkeys(visible(kind, "relationship") for kind in value))
            else:
                value = visible(value, field)
            if field == "email" and not re.fullmatch(r"[^\s@]+@[^\s@.]+(\.[^\s@.]+)+", value):
                raise ToolError(f"{value!r} is not an email address")
            kept[field] = value
        return kept

    def free(self, number: str, own: int | None = None) -> None:
        if number == self.user["phone_number"]:
            raise ToolError(f"{number} is the user's own number")
        other = self.contacts.get(number)
        if other and other["id"] != own:
            raise ToolError(f"{number} is already in the contacts: {other['name']}, id {other['id']}")

    def create_contact(self, name: str, phone_number: str, **more: Any) -> dict:
        contact = {"id": self.highest["contacts"] + 1} | self.details({"name": name, "phone_number": phone_number} | more)
        self.free(contact["phone_number"])
        self.state.setdefault("contacts", []).append(contact)
        return {"created": contact}

    def update_contact(self, contact_id: int, **changes: Any) -> dict:
        contact = self.find("contacts", contact_id, "search_contacts")
        if not changes:
            raise ToolError("Nothing to change: give at least one of name, phone_number, email, relationships and address")
        changes = self.details(changes)
        self.free(changes.get("phone_number", contact["phone_number"]), contact_id)
        contact.update(changes)
        return {"updated": contact}

    def delete_contact(self, contact_id: int) -> dict:
        contact = self.find("contacts", contact_id, "search_contacts")
        self.state["contacts"].remove(contact)
        return {"deleted": contact}

    # Messages.

    def shown(self, message: dict) -> dict:
        """A message with the name of the contact it is from or to."""
        contact = self.contacts.get(message["phone_number"])
        who = {"from" if message["direction"] == "received" else "to": contact["name"] if contact else "not in the contacts"}
        return {"id": message["id"], "direction": message["direction"], **who, "phone_number": message["phone_number"], "time": message["time"], "transcript" if message["kind"] == "voice" else "text": message["text"]}

    def messages(self, kind: str, query: str, phone_number: str, page_index: int, page_limit: int, sort_by: str) -> dict:
        wanted = self.number(phone_number) if phone_number else None
        found = [message for message in self.state.get("messages", []) if message["kind"] == kind and wanted in (None, message["phone_number"])]
        if query:
            scores = [hits(query, message["text"], self.contacts.get(message["phone_number"], {}).get("name", "")) for message in found]
            found = [message for score, message in zip(scores, found, strict=True) if 2 * score > max(scores)]
        found.sort(key=lambda message: (message["time"], message["id"]), reverse=sort_by == "newest")
        return self.page("messages", [self.shown(message) for message in found], page_index, page_limit)

    def send(self, kind: str, phone_number: str, message: str) -> dict:
        number = self.number(phone_number)
        if number == self.user["phone_number"]:
            raise ToolError(f"{number} is the user's own number")
        sent = {"id": self.highest["messages"] + 1, "kind": kind, "direction": "sent", "phone_number": number, "text": visible(message, "message"), "time": self.now.isoformat()}
        self.state.setdefault("messages", []).append(sent)
        return {"sent": self.shown(sent)}

    def show_messages(self, query: str = "", phone_number: str = "", page_index: int = 0, page_limit: int = 20, sort_by: str = "newest") -> dict:
        return self.messages("text", query, phone_number, page_index, page_limit, sort_by)

    def show_voice_messages(self, query: str = "", phone_number: str = "", page_index: int = 0, page_limit: int = 20, sort_by: str = "newest") -> dict:
        return self.messages("voice", query, phone_number, page_index, page_limit, sort_by)

    def send_text_message(self, phone_number: str, message: str) -> dict:
        return self.send("text", phone_number, message)

    def send_voice_message(self, phone_number: str, message: str) -> dict:
        return self.send("voice", phone_number, message)

    def delete_message(self, message_id: int) -> dict:
        message = self.find("messages", message_id, "show_messages or show_voice_messages")
        self.state["messages"].remove(message)
        return {"deleted": self.shown(message)}

    # Alarms.

    @staticmethod
    def moment(alarm: dict) -> datetime:
        return datetime.combine(date.fromisoformat(alarm["date"]), time(alarm["hour"], alarm["minute"]))

    def coming(self, alarm: dict) -> date:
        """The day the clock next shows the alarm's time, on one of its days if it has any."""
        days = [self.today + timedelta(after) for after in range(8)]
        return next(day for day in days if datetime.combine(day, time(alarm["hour"], alarm["minute"])) > self.now and DAYS[day.weekday()] in alarm.get("days", DAYS))

    def told(self, alarm: dict) -> dict:
        """An alarm as it is shown."""
        rings = (self.moment(alarm) if "date" in alarm else datetime.combine(self.coming(alarm), time(alarm["hour"], alarm["minute"]))) if alarm["enabled"] else None
        when = {"repeats_on": alarm["days"]} if "days" in alarm else {"rings_once_on": alarm["date"]}
        return {"id": alarm["id"], "time": f"{alarm['hour']:02}:{alarm['minute']:02}", "label": alarm.get("label", ""), "enabled": alarm["enabled"], **when, "next_ring": f"{rings:%A %Y-%m-%d %H:%M}" if rings else None}

    def planned(self, alarm: dict, changes: dict) -> dict:
        """The alarm with the changes, one of days and date in place of the other."""
        if "days" in changes and "date" in changes:
            raise ToolError("Give days, for an alarm that repeats every week, or date, for one that rings once, not both")
        if "days" in changes:
            alarm, changes = {key: value for key, value in alarm.items() if key != "date"}, changes | {"days": [day for day in DAYS if day in changes["days"]]}
        if "date" in changes:
            try:
                date.fromisoformat(changes["date"])
            except ValueError:
                raise ToolError(f"date: {changes['date']!r} is not a date as YYYY-MM-DD") from None
            if not re.fullmatch(DATE["pattern"][1:-1], changes["date"], re.ASCII):
                raise ToolError(f"date: {changes['date']!r} is not a date as YYYY-MM-DD in this century")
            alarm = {key: value for key, value in alarm.items() if key != "days"}
        if "label" in changes:
            changes = changes | {"label": visible(changes["label"], "label")}
        alarm = alarm | changes
        if "date" in changes and self.moment(alarm) <= self.now:
            raise ToolError(f"{alarm['date']} {alarm['hour']:02}:{alarm['minute']:02} has passed: it is {self.now:%A %Y-%m-%d %H:%M}")
        if "days" not in alarm and ("date" not in alarm or alarm["enabled"] and self.moment(alarm) <= self.now):
            alarm["date"] = self.coming(alarm).isoformat()
        return alarm

    def same(self, alarm: dict) -> dict | None:
        """Another alarm like this one, on or off."""
        return next((other for other in self.state.get("alarms", []) if other["id"] != alarm["id"] and all(other.get(key) == alarm.get(key) for key in ("hour", "minute", "label", "days", "date"))), None)

    def show_alarms(self) -> dict:
        return {"now": f"{self.now:%A %Y-%m-%d %H:%M}", "alarms": [self.told(alarm) for alarm in sorted(self.state.get("alarms", []), key=lambda alarm: (alarm["hour"], alarm["minute"], alarm["id"]))]}

    def set_alarm(self, hour: int, minute: int, **more: Any) -> dict:
        alarm = self.planned({"id": 0, "hour": hour, "minute": minute, "enabled": True}, more)
        if there := self.same(alarm):
            was, there["enabled"] = there["enabled"], True
            return {"set": self.told(there), "note": "This alarm was there already" + (", and on" if was else ": it is switched on again")}
        alarm["id"] = self.highest["alarms"] + 1
        self.state.setdefault("alarms", []).append(alarm)
        return {"set": self.told(alarm)}

    def update_alarm(self, alarm_id: int, **changes: Any) -> dict:
        alarm = self.find("alarms", alarm_id, "show_alarms")
        if not changes:
            raise ToolError("Nothing to change: give at least one of enabled, hour, minute, label, days and date")
        after = self.planned(alarm, changes)
        alarm.clear()
        alarm.update(after)
        return {"updated": self.told(alarm)}

    def delete_alarm(self, alarm_id: int) -> dict:
        alarm = self.find("alarms", alarm_id, "show_alarms")
        self.state["alarms"].remove(alarm)
        return {"deleted": self.told(alarm)}
