"""Writes each case's task list (a project tool's CSV export, a Markdown checklist, or tasks told in the prompt), its
use case and verifier, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
from checks import has_valid_order  # noqa: E402
from ordering import FILES, answer  # noqa: E402

CONFERENCE = {
    "Set the date": [],
    "Set the budget": [],
    "Book the AV crew": ["Book the venue"],
    "Book the venue": ["Set the date", "Set the budget"],
    "Confirm the keynote speaker": ["Set the date"],
    "Open the call for talks": ["Set the date"],
    "Close the call for talks": ["Open the call for talks"],
    "Pick the talks": ["Close the call for talks"],
    "Build the schedule": ["Pick the talks", "Confirm the keynote speaker", "Book the venue"],
    "Open registration": ["Book the venue", "Set the budget"],
    "Close registration": ["Open registration"],
    "Order catering": ["Close registration", "Book the venue"],
    "Print badges": ["Close registration"],
    "Print the programme": ["Build the schedule"],
    "Rehearse with speakers": ["Build the schedule", "Book the AV crew"],
    "Send the attendee info pack": ["Build the schedule", "Close registration"],
}
OWNERS = ["Priya", "Tom", "Ines", "Kwame"]
MOVE = {
    "Sign the new lease": [],
    "Give notice on the old office": ["Sign the new lease"],
    "Plan the floor layout": ["Sign the new lease"],
    "Order furniture": ["Plan the floor layout"],
    "Book the movers": ["Pick the move date"],
    "Pick the move date": ["Confirm the internet install date"],
    "Confirm the internet install date": ["Sign the new lease", "Book the movers"],
    "Pack the desks": ["Pick the move date"],
    "Move the servers": ["Confirm the internet install date", "Pick the move date"],
    "Update the address on the website": ["Move the servers"],
    "Hand back the old keys": ["Pack the desks", "Give notice on the old office"],
}
LAUNCH = {
    "Write the launch blog post": ["Record the demo video"],
    "Freeze features": [],
    "Record the demo video": ["Fix the last release blockers"],
    "Fix the last release blockers": ["Freeze features"],
    "Publish the release": ["Write the launch blog post", "Update the docs site"],
    "Email existing customers": ["Publish the release"],
    "Post on social media": ["Email existing customers"],
}
WEDDING = {  # each task named as the message names it
    "setting the date": [],
    "booking the venue": ["setting the date"],
    "finalising the guest list": ["booking the venue"],
    "sending the invitations": ["finalising the guest list", "booking the venue"],
    "ordering the cake": ["setting the date"],
}
RENOVATION = {
    "plumbing": [],
    "electrics": [],
    "plastering": ["electrics"],
    "painting": ["plastering"],
    "flooring": ["painting"],
    "kitchen fitting": ["electrics", "plumbing"],
}


def write_csv(case, name, tasks, extra):
    (FILES / case).mkdir(parents=True, exist_ok=True)
    with (FILES / case / name).open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Task", "Owner", "Status", "Depends on"])
        for n, (title, needs) in enumerate(tasks.items()):
            writer.writerow([title, OWNERS[n % len(OWNERS)], extra[n % len(extra)], "; ".join(needs)])


def write_checklist(case, name, tasks):
    (FILES / case).mkdir(parents=True, exist_ok=True)
    lines = ["# Launch checklist", ""]
    lines += [f"- [ ] {title}" + (f" (after: {', '.join(needs)})" if needs else "") for title, needs in tasks.items()]
    (FILES / case / name).write_text("\n".join(lines) + "\n")


write_csv("001", "conference_tasks.csv", CONFERENCE, ["Not started"])
write_csv("003", "office_move_plan.csv", MOVE, ["Not started", "In progress"])
write_checklist("004", "launch_checklist.md", LAUNCH)

CASES = {
    "001": ("conference_tasks.csv", "from_csv", None,
            "I exported our conference planning board, it's attached. Can you put the tasks in an order we can"
            " actually work through, so nothing gets started before the things it depends on?"),
    "002": (None, None, WEDDING,
            "Wedding planning question. What's left is setting the date, booking the venue, finalising the guest list,"
            " sending the invitations and ordering the cake. The venue can only be booked once the date is set, the"
            " guest list has to wait for the venue, the invitations need both the guest list and the venue, and the"
            " cake can't be ordered until we have a date. What order should we do these in?"),
    "003": ("office_move_plan.csv", "from_csv", None,
            "Here's the office move plan our ops lead put together in the project tool. What"
            " order do the tasks need to happen in?"),
    "004": ("launch_checklist.md", "from_checklist", None,
            "attached is our release checklist, each item says what it comes after. what's the order?"),
    "005": (None, None, RENOVATION,
            "We're redoing the kitchen and living room. The jobs are plumbing, electrics, plastering, painting, flooring"
            " and kitchen fitting. Plastering has to come after the electrics, painting after plastering, flooring after"
            " painting, and the kitchen can only be fitted once the electrics and plumbing are done. Can you give me an"
            " order to book the trades in?"),
}
for case, (name, reader, told, prompt) in CASES.items():
    entry = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    if name:
        entry["files"] = {name: f"use-cases/files/{case}/{name}"}
        body = f'from ordering import answer, check_answer, {reader}\n\nTASKS = {reader}("{case}", "{name}")\n'
        about = name
    else:
        body = "from ordering import answer, check_answer\n\n# The tasks and what each comes after, as the prompt tells them.\nTASKS = {\n"
        body += "".join(f"    {t!r}: {n!r},\n" for t, n in told.items()) + "}\n"
        about = "the tasks told in the prompt"
    (task / f"use-cases/{case}.json").write_text(json.dumps(entry, indent=2) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of event-order-planner: {about}."""\n\n{body}EXPECTED = answer(TASKS)\n\n\n'
        "def check(run):\n    return check_answer(run, TASKS, EXPECTED)\n".replace("'", '"'))

for case, tasks in {"001": CONFERENCE, "002": WEDDING, "003": MOVE, "004": LAUNCH, "005": RENOVATION}.items():
    print(case, answer(tasks)[:3], len(tasks))
# No case is degenerate: each plausible mistake changes some case's answer.
assert not has_valid_order(LAUNCH) and has_valid_order({t: [n for n in needs if n in LAUNCH] for t, needs in LAUNCH.items()})
print("a prerequisite missing from the list ignored: changes case 004")
assert not has_valid_order(MOVE)
print("the cycle in the move plan missed: changes case 003")
listed = list(CONFERENCE)
assert any(listed.index(need) > listed.index(t) for t, needs in CONFERENCE.items() for need in needs)
print("the export's own row order taken as the answer: changes case 001")
assert has_valid_order(WEDDING) and has_valid_order(RENOVATION)
