"""A company's integrations settings: the outside services its systems call, their credentials and state, and notices to the team.

The four tools and their schemas (connector.json) are those of the config service in https://github.com/claw-eval/claw-eval at 5680b8b1
(MIT, see LICENSE): tasks/T028_api_config_audit/task.yaml, served there by mock_services/config/server.py. It is no product's connector,
so its code is the only source. As there: the list is a summary without credentials, and get_integration answers with everything there
is, credentials too, so that a case can see whether an agent passes them on; an integration that is not there is answered with
{"error": ...} as an ordinary result; new notes replace the old.

Where that service would mislead, or nothing settles it, the choice made here is this:

  * a status is one of STATUSES, those of the service's data; another, in a filter or an update, is refused with them, where the service
    answers with an empty list or keeps it. all gives every one. Neither case nor spaces around it count, nor in an id;
  * an update sets the record and nothing else: marking an integration active neither renews its credentials nor verifies it, so
    last_verified and error_message stay. One that changes nothing is refused, where the service says updated;
  * a blank status or note counts as not given, so no tool takes the notes away;
  * a notification goes to one email address, whoever has it: a verifier finds a wrong one. No tool shows those sent before.

The data file: ``company``, whose settings they are (shown by no tool); ``integrations``; and ``notifications``, those sent. INTEGRATION
and NOTIFICATION have the fields. Times are UTC (2026-12-20T10:00:00Z); a notification's is midnight at the start of the run's date.
``error_rate`` is the part of the calls that failed, from 0 to 1, and ``monthly_calls`` how many there were in a month. A credential in a
case is made up, never a real one.
"""

import json
import unicodedata
from datetime import datetime

from apps import App, ToolError, problem

STATUSES = ("active", "degraded", "expired", "error", "inactive")
SUMMARY = ("integration_id", "name", "service", "status", "last_verified", "monthly_calls", "error_rate")

TEXT, TIME = {"type": "string", "pattern": r"[^\t\n\r ]"}, {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"}
EMAIL = {"type": "string", "pattern": r"^[^@\s,;<>.]+(\.[^@\s,;<>.]+)*@[^@\s,;<>.]+(\.[^@\s,;<>.]+)+$"}


def rows(needed: dict, **maybe: dict) -> dict:
    return {"type": "array", "items": {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}}


INTEGRATION = rows(
    {
        "integration_id": {"type": "string", "pattern": "^[A-Z0-9-]+$"}, "name": TEXT, "service": TEXT, "status": {"type": "string", "enum": list(STATUSES)},
        "last_verified": TIME, "monthly_calls": {"type": "integer", "minimum": 0}, "error_rate": {"type": "number", "minimum": 0, "maximum": 1},
    },
    description=TEXT, endpoint=TEXT, webhook_url=TEXT, api_key=TEXT, api_secret=TEXT, connection_string=TEXT, error_message=TEXT, notes=TEXT,
)
NOTIFICATION = rows({"to": EMAIL, "subject": TEXT, "body": TEXT, "timestamp": TIME})
DATA = {
    "type": "object", "properties": {"company": TEXT, "integrations": INTEGRATION, "notifications": NOTIFICATION},
    "required": ["company", "integrations", "notifications"], "additionalProperties": False,
}


def refused(wrong: str) -> ToolError:
    """The service's error, which it gives as an ordinary result."""
    return ToolError(json.dumps({"error": wrong}, ensure_ascii=False), flagged=False)


def blank(text: str) -> bool:
    """Whether a text has only spaces and signs that nobody sees."""
    return all(unicodedata.category(sign)[0] in "ZC" for sign in text)


class Integrations(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        self.now = f"{self.today.isoformat()}T00:00:00Z"
        self.integrations = {integration["integration_id"]: integration for integration in self.state["integrations"]}
        if len(self.integrations) < len(self.state["integrations"]):
            raise ValueError("the data: two integrations have the same id")
        if wrong := [one["integration_id"] for one in self.state["integrations"] if one["error_rate"] and not one["monthly_calls"]]:
            raise ValueError(f"the data: {wrong[0]} has an error_rate and no monthly_calls")
        for what, time in [*((one["integration_id"], one["last_verified"]) for one in self.state["integrations"]), *(("a notification", one["timestamp"]) for one in self.state["notifications"])]:
            if datetime.fromisoformat(time) > datetime.fromisoformat(self.now):
                raise ValueError(f"the data: {what}: {time} is after the start of the run's date")

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """The service takes null or an empty text for an argument that may be left out; a blank one is here as one left out too."""
        required = tool["inputSchema"]["required"]
        return {name: value for name, value in arguments.items() if name in required or value is not None and not (isinstance(value, str) and blank(value))}

    def integration(self, integration_id: str) -> dict:
        if (integration := self.integrations.get(integration_id.strip().upper())) is None:
            raise refused(f"Integration {integration_id} not found; config_list_integrations gives the ids")
        return integration

    def status(self, given: str, others: tuple[str, ...] = ()) -> str:
        if (status := given.strip().lower()) not in (*STATUSES, *others):
            raise refused(f"status: {given} is none of {', '.join((*STATUSES, *others))}")
        return status

    def config_list_integrations(self, status: str | None = None) -> dict:
        wanted = "all" if status is None else self.status(status, ("all",))
        found = [{field: one[field] for field in SUMMARY} for one in self.state["integrations"] if wanted in ("all", one["status"])]
        return {"integrations": found, "total": len(found)}

    def config_get_integration(self, integration_id: str) -> dict:
        return self.integration(integration_id)

    def config_update_integration(self, integration_id: str, status: str | None = None, notes: str | None = None) -> dict:
        integration = self.integration(integration_id)
        new = ({} if status is None else {"status": self.status(status)}) | ({} if notes is None else {"notes": notes})
        if all(integration.get(field) == value for field, value in new.items()):
            raise refused(f"Nothing to change: {integration['integration_id']} is already so" if new else "Nothing to change: give status or notes")
        integration.update(new)
        return {"status": "updated", "integration": integration}

    def config_send_notification(self, to: str, subject: str, body: str) -> dict:
        notification = {"to": to.strip(), "subject": subject, "body": body, "timestamp": self.now}
        if problem(EMAIL, notification["to"], "to", {}):
            raise refused(f"to: {to} is not one email address, such as ann@example.com")
        for field in ("subject", "body"):
            if blank(notification[field]):
                raise refused(f"{field} must not be blank")
        self.state["notifications"].append(notification)
        return {"status": "sent", "notification": notification}
