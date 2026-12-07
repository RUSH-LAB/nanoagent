"""Closes two no-degenerate gaps of uk-dbt-flight-policy. Usage: python gaps.py <task folder>.
- Train tie (case 005, Rory Campbell): KLM's Edinburgh fare becomes exactly the train fare plus the cheapest Heathrow
  fare the train can catch (11200 + 63300), so the rule "keep the origin only if lower" decides it.
- Mixed premium offer (case 001, Declan Quinn): Qatar's and JAL's premium economy fares that day are sold out, leaving
  only Finnair's via Helsinki (300 + 790 minutes), one flight over 5 hours and one not."""

import json
import sys
from pathlib import Path

T = Path(sys.argv[1])


def edit(case, change):
    path = T / f"use-cases/files/{case}/offers.json"
    raw = path.read_text(encoding="utf-8")
    offers = json.loads(raw)
    change({offer["offer_id"]: offer for offer in offers})
    path.write_text(json.dumps(offers, indent=2 if raw.startswith("[\n  {") else 1, ensure_ascii=False) + "\n", encoding="utf-8")


def tie(offers):
    if offers["XPTB-4KCU"]["fare_cents"] == 76900:
        offers["XPTB-4KCU"]["fare_cents"] = 11200 + offers["8SPC-HDA2"]["fare_cents"]


def mixed(offers):
    for offer_id in ("FD5W-9H7H", "Y4N6-XRY5"):
        offers[offer_id]["seats_available"] = False


edit("005", tie)
edit("001", mixed)
print("ok")
