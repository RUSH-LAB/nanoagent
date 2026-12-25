"""A company's contacts: finding a colleague, and sending them a message.

The three tools and their schemas (connector.json) are those of the contacts service in https://github.com/claw-eval/claw-eval at
5680b8b1 (MIT, see LICENSE): tasks/T010_contact_lookup/task.yaml, served there by mock_services/contacts/server.py. It is no product's
connector, so its code is the only source for what they answer. As there: a search gives each contact whole, a blank query everyone, and
what goes wrong is answered with {"error": ...} as an ordinary result.

Where the service would mislead, or nothing settles it, the choice made here is this:

  * a search finds who has any word of the query, in any field but the id, whatever its case, accents or plural, those with most of them
    first, then those with whole words of it in the name, then with beginnings; the service wants the whole query within one field;
  * a query that is a number of 7 digits or more finds only who has that phone, however it is written, with or without its country code;
  * ``department`` holds with all its words or their beginnings; a blank one counts as left out, and one that no contact has is refused with those there are;
  * a message to nobody's id, which the service sends, and a blank one are refused. A message is sent at the start of the run's date, UTC;
  * nobody answers, and no tool shows what was sent.

The data file: ``user`` {name, email}, whose contacts they are; ``contacts``: {contact_id, name}, maybe the texts department, title, email,
phone, location, note, notes and specialization, and the lists skills and responsibilities; and ``messages``, those sent, in order, at first
mostly []: {contact_id, message, timestamp}, as 2026-12-21T09:14:05+00:00.
"""

import json
import re
from datetime import UTC, datetime, time

from apps import App, ToolError, hits, problem

TEXT = {"type": "string", "pattern": r"\S"}
TEXTS = {"type": "array", "items": TEXT}


def shape(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


FIELDS = dict.fromkeys(("department", "title", "email", "phone", "location", "note", "notes", "specialization"), TEXT) | {"skills": TEXTS, "responsibilities": TEXTS}
DATA = shape({
    "user": shape({"name": TEXT, "email": TEXT}),
    "contacts": {"type": "array", "items": shape({"contact_id": TEXT, "name": TEXT}, **FIELDS)},
    "messages": {"type": "array", "items": shape({"contact_id": TEXT, "message": TEXT, "timestamp": TEXT | {"pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+00:00$"}})},
})


def refused(wrong: str) -> ToolError:
    """The service's error, which it gives as an ordinary result."""
    return ToolError(json.dumps({"error": wrong}, ensure_ascii=False), flagged=False)


def digits(text: str) -> str:
    return re.sub("[^0-9]", "", text)


def called(number: str, phone: str) -> bool:
    """Whether two phone numbers, in digits, are the same, one maybe without its country or area code."""
    return min(len(number), len(phone)) >= 7 and (number.endswith(phone) or phone.endswith(number))


class Contacts(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = datetime.combine(self.today, time(), UTC)
        self.contacts = {contact["contact_id"]: contact for contact in self.state["contacts"]}
        if len(self.contacts) != len(self.state["contacts"]):
            raise ValueError("contacts: two have the same contact_id")
        times = [datetime.fromisoformat(message["timestamp"]) for message in self.state["messages"]]
        if times != sorted(times) or times and times[-1] > self.now:
            raise ValueError("messages are not in order of time, or one is from after the start of the run's date")
        if unknown := {message["contact_id"] for message in self.state["messages"]} - set(self.contacts):
            raise ValueError(f"messages: {sorted(unknown)} are no contacts' ids")

    def contact(self, contact_id: str) -> dict:
        if contact_id not in self.contacts:
            raise refused(f"Contact {contact_id} not found: contacts_search gives each contact_id")
        return self.contacts[contact_id]

    def contacts_search(self, query: str, department: str = "") -> dict:
        found = self.state["contacts"]
        if department.strip():
            wanted = hits(department, department)
            found = [contact for contact in found if hits(department, contact.get("department", ""), start=True) == wanted > 0]
            if not found:
                raise refused(f"No contact is in a department {department!r:.80}. There are: {', '.join(sorted({contact['department'] for contact in self.state['contacts'] if 'department' in contact}))}")
        if query.strip():
            number = digits(query) if re.fullmatch(r"[0-9 ()+.\-]+", query) else ""
            scores = {}
            for contact in found:
                texts = [text for key, value in contact.items() if key != "contact_id" for text in (value if isinstance(value, list) else [value])]
                phone = digits(contact.get("phone", ""))
                score = called(number, phone) if len(number) >= 7 else max(hits(query, *texts, start=True), len(number) > 3 and number in phone)
                scores[contact["contact_id"]] = (score, hits(query, contact["name"]), hits(query, contact["name"], start=True))
            found = sorted((contact for contact in found if scores[contact["contact_id"]][0]), key=lambda contact: scores[contact["contact_id"]], reverse=True)
        return {"contacts": found, "total": len(found)}

    def contacts_get(self, contact_id: str) -> dict:
        return self.contact(contact_id)

    def contacts_send_message(self, contact_id: str, message: str) -> dict:
        self.contact(contact_id)
        if not message.strip():
            raise refused("message is empty: write what to send")
        record = {"contact_id": contact_id, "message": message, "timestamp": self.now.isoformat()}
        self.state["messages"].append(record)
        return {"status": "sent", "record": record}
