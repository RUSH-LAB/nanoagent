"""Writes flight-router's use cases and verifiers (every case starts with OpenFlights' airports.dat and routes.dat)
and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import json
import shutil
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import checks  # noqa: E402
from route import answer  # noqa: E402

CASES = {
    "001": ("Tromso", "Ushuaia", "Tromsø to Ushuaia, written without the ø",
            "I've got this daydream of flying from the top of the world to the bottom, Tromso to Ushuaia. I downloaded"
            " the OpenFlights airport and route files to play with it. Going by those, what's the fewest flights it"
            " would take, and which way?"),
    "002": ("IRP", "BUX", "Isiro to Bunia, whose only direct flight goes the other way",
            "graph homework with the openflights data in this folder. fewest flights from IRP to BUX, and the route?"),
    "003": ("Edinburgh", "Newcastle, South Africa", "Edinburgh to Newcastle in South Africa, whose airport no flight reaches",
            "A friend of mine just started teaching in Newcastle, South Africa (not the one down the road from me!)."
            " Going by the OpenFlights files I've put here, what's the fewest flights from Edinburgh to get to her,"
            " and which way?"),
    "004": ("Lifou", "Paris", "Lifou in New Caledonia to Paris, which no route joins",
            "For a blog post about remote islands I'm using the OpenFlights route data (the airports and routes files are"
            " attached). How many flights does it take to get from Lifou to Paris, and through where?"),
    "005": ("Melbourne, Australia", "Atlanta", "Melbourne in Australia to Atlanta",
            "Forwarding a question from my uncle: \"what's the least number of flights from Melbourne, Australia to"
            " Atlanta?\" He wants the route too. I've got the OpenFlights airports and routes files here if that helps."),
}
source = task / "use-cases/files/001"
for case, (origin, destination, about, prompt) in CASES.items():
    folder = task / f"use-cases/files/{case}"
    if False:
        folder.mkdir(parents=True, exist_ok=True)
        for name in ["airports.dat", "routes.dat"]:
            shutil.copyfile(source / name, folder / name)
    files = {name: f"use-cases/files/001/{name}" for name in ["airports.dat", "routes.dat"]}
    (task / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": files}, indent=2, ensure_ascii=False) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of flight-router: {about}."""\n\nfrom route import answer, check_answer\n\n'
        f"# The trip as the prompt names it.\nORIGIN, DESTINATION = {json.dumps(origin)}, {json.dumps(destination)}\n"
        "EXPECTED = answer(ORIGIN, DESTINATION)\n\n\n"
        "def check(run):\n    return check_answer(run, ORIGIN, DESTINATION, EXPECTED)\n")
    print(case, answer(origin, destination))

# No case is degenerate: each plausible mistake changes some case's answer.
assert checks.fewest_legs(["BUX"], ["IRP"]) == 1 and answer("IRP", "BUX")[1] == "Flights: 4"
print("flights read both ways: changes case 002")
assert answer("Edinburgh", "Newcastle") != answer("Edinburgh", "Newcastle, South Africa")
assert answer("Melbourne", "Atlanta")[1] != answer("Melbourne, Australia", "Atlanta")[1]
print("the country ignored: changes cases 003 and 005")
assert checks.resolve("Tromso")[1] == ["TOS"]
print("ø not folded to o: case 001 finds no city")
