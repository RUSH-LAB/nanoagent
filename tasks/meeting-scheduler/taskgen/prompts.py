"""Writes meeting-scheduler's use cases: the rooms and meetings in the message, each attendee's calendar export
attached. Run from the repo root."""

import json
from pathlib import Path

PEOPLE = ["ana", "ben", "cleo", "dev", "eve", "finn", "gia"]
PROMPTS = {
    "001": "Can you work out next week's meeting schedule for the product team? Everyone's calendar export is attached. "
           "Our rooms are Oak (4 seats), Pine (6) and Elm (10). The meetings: sprint planning with Ana, Cleo, Dev and "
           "Eve, 1 hour, room for 4. Design review with Cleo, Eve and Gia, 2 hours, it needs 6 seats because we put it "
           "on the big screen. Budget check-in with Cleo and Eve, 1 hour, 3 seats, has to be Friday. Hiring sync with "
           "Finn and Gia, 1 hour, 3 seats. Vendor call with Eve and Finn, 1 hour, 3 seats. Roadmap with Ana and Eve, "
           "2 hours, 3 seats, on Monday. Retro with Ben, Cleo, Dev and Finn, 1 hour, 5 seats. Onboarding with Dev, Eve "
           "and Finn, 2 hours, 3 seats, Monday too. Fit in as many as you can and save it as schedule.csv.",
    "002": "I have to book rooms for all of next week's meetings at the foundation and I don't think they all fit. The "
           "rooms are Oak with 3 seats, Pine with 5 and Elm with 10, and I've attached everyone's calendars. Meetings: "
           "Board prep (Ben, Dev, Gia), 1 hour, 3 seats. Grant report (Dev, Gia), 1 hour, 3 seats, Wednesday. "
           "Volunteer training (Cleo, Dev), 1 hour, 3 seats. Donor call (Ben, Dev), 1 hour, 2 seats, Friday. "
           "Newsletter (Ana, Eve, Finn), 2 hours, 7 seats since the volunteers join. Events sync (Ana, Cleo, Eve, "
           "Finn), 1 hour, 5 seats. Finance review (Ben, Cleo, Dev, Finn), 1 hour, 4 seats. Partner meeting (Cleo, "
           "Dev, Eve, Finn), 1 hour, 5 seats. Staff 1:1s (Ben, Eve), 1 hour, 5 seats, Tuesday. Please get as many in "
           "as possible and give me schedule.csv.",
    "003": "Our lab needs a schedule for the coming week. Calendars for everyone are attached. Rooms: Oak seats 3, "
           "Pine 5, Elm 8. What we want to meet about, all 1 hour unless I say otherwise: lab meeting with Ana and Dev "
           "(3 seats), journal club with Eve and Gia for 2 hours (2 seats), thesis committee with Cleo, Eve and Gia "
           "(6 seats, the external members come in), safety briefing with Ben and Finn (3 seats), data review with "
           "Ana, Dev and Finn (3 seats), grant writing with Dev and Finn (3 seats), seminar prep with Ana, Ben, Cleo "
           "and Dev for 2 hours (5 seats), equipment demo with Ana, Dev, Finn and Gia (5 seats), and paper planning "
           "with Cleo, Dev, Eve and Finn (4 seats). Can you fit the most meetings you can and write schedule.csv?",
    "004": "Help me plan the week at the restaurant group office. I attached everyone's calendar. Rooms are Oak (3 "
           "seats), Pine (5) and Elm (8). Meetings, 1 hour each except where noted: menu tasting, Cleo and Finn, 2 "
           "seats. Supplier call, Ana, Ben and Cleo, 4 seats. Shift planning, Cleo, Dev, Eve and Finn, 5 seats. Health "
           "inspection prep, Cleo, Eve and Gia, 3 seats. Marketing sync, Ana, Dev, Eve and Finn, 5 seats, Wednesday. "
           "Catering review, Ben, Cleo, Dev and Eve, 4 seats, also Wednesday. Inventory, Cleo, Dev and Gia, 7 seats "
           "because the kitchen leads sit in. Training, Ben and Gia, 2 hours, 2 seats. Owners meeting, Dev and Gia, 2 "
           "hours, 6 seats. Schedule as many meetings as will fit and save schedule.csv please.",
    "005": "Could you schedule this week's meetings for the agency team into our rooms? Oak has 4 seats, Pine 5, Elm 8. "
           "Calendars attached. Client kickoff: Cleo, Eve, Gia, 1 hour, 3 seats. Code review: Ana, Ben, Gia, 1 hour, 3 "
           "seats. Architecture: Ben and Eve, 1 hour, 3 seats, Thursday. Standup deep dive: Ben, Cleo, Dev, 1 hour, 3 "
           "seats. QA triage: Ana and Dev, 2 hours, 3 seats. Release planning: Eve and Finn, 2 hours, 3 seats. "
           "Customer demo: Cleo and Dev, 2 hours, 2 seats, Friday. Ops review: Ana, Ben, Dev and Gia, 2 hours, 7 seats. "
           "Hold as many as possible, and save the plan as schedule.csv.",
}
for case, prompt in PROMPTS.items():
    assert not set("{}=;|>+") & set(prompt), case
    files = {f"{person}.ics": f"use-cases/files/{case}/{person}.ics" for person in PEOPLE}
    Path(f"tasks/meeting-scheduler/use-cases/{case}.json").write_text(
        json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2,
                   ensure_ascii=False) + "\n", encoding="utf-8")
