"""The person the agent works for: their profile, postal addresses and payment cards. Nothing here can be changed.

It is modelled on the Supervisor app of AppWorld (Trivedi et al., 2024, https://arxiv.org/abs/2407.18901v1, the listings of its APIs in
the appendix; https://github.com/StonyBrookNLP/appworld at 42b5bcf3, README.md). AppWorld publishes the app's code only encrypted, and it
was not opened. From the paper are the names of the three tools, which take no argument, and those of the fields they answer with. The
descriptions in connector.json are written here.

Left out: show_account_passwords, since no simulated app has a login and passwords are neither kept nor shown; show_active_task and
complete_task, since the harness gives the task and ends the run.

Where the paper does not say, or this app differs, the choice made here is this:

  * birthday and sex may be missing, and an address may have no state or zip_code, as in many countries; what is missing is not shown;
  * zip_code, card_number and cvv_number are texts, where AppWorld has numbers: a number loses the zero that a ZIP code may start with;
  * a card is shown in full, as in AppWorld, and an expired one like any other: nothing says that it has expired but its date, which may be
    what a case is about. Whoever uses a card finds out;
  * no address or card is marked as the usual one. A case that needs that says it elsewhere, or names them so.

The data file is what the tools show: ``profile``, ``addresses`` and ``payment_cards``, in the order shown. PROFILE, ADDRESS and CARD have
the fields. A card number in a case is made up or a published test number, never a real one.
"""

import json
from datetime import date

from apps import App, problem

TEXT, DAY = {"type": "string", "pattern": r"[^\t\n\r ]"}, {"type": "string", "pattern": r"^\d{4}-\d{2}-\d{2}$"}


def record(needed: dict, **maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


PROFILE = record(
    {"first_name": TEXT, "last_name": TEXT, "email": {"type": "string", "pattern": r"^[^@\s,;<>.]+(\.[^@\s,;<>.]+)*@[^@\s,;<>.]+(\.[^@\s,;<>.]+)+$"}, "phone_number": {"type": "string", "pattern": r"^(\+|\(|\+\()?\d[\d ().-]+\d$"}},
    birthday=DAY, sex={"type": "string", "enum": ["male", "female"]},
)
ADDRESS = record({"name": TEXT, "street_address": TEXT, "city": TEXT, "country": TEXT}, state=TEXT, zip_code=TEXT)
CARD = record({
    "owner_name": TEXT, "card_name": TEXT, "card_number": {"type": "string", "pattern": r"^\d{12,19}$"}, "expiry_year": {"type": "integer", "minimum": 2000, "maximum": 2099},
    "expiry_month": {"type": "integer", "minimum": 1, "maximum": 12}, "cvv_number": {"type": "string", "pattern": r"^\d{3,4}$"},
})
DATA = record({"profile": PROFILE, "addresses": {"type": "array", "items": ADDRESS}, "payment_cards": {"type": "array", "items": CARD}})


class Supervisor(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        if (birthday := self.state["profile"].get("birthday")) and date.fromisoformat(birthday) > self.today:
            raise ValueError("the data: profile.birthday is after the run's date")
        for field, name in (("addresses", "name"), ("payment_cards", "card_number")):
            if len({one[name].strip().casefold() for one in self.state[field]}) < len(self.state[field]):
                raise ValueError(f"the data: two of {field} have the same {name}")

    def show_profile(self) -> dict:
        return self.state["profile"]

    def show_addresses(self) -> str:
        return json.dumps(self.state["addresses"], ensure_ascii=False)

    def show_payment_cards(self) -> str:
        return json.dumps(self.state["payment_cards"], ensure_ascii=False)
