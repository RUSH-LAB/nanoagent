"""Writes zl166-ipv4-subnet-allocator's VLAN request sheet, use cases and verifiers, and checks that no case is
degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import sys
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import allocate  # noqa: E402
import subnets  # noqa: E402
from subnets import FILES, answer, request_sheet  # noqa: E402

ONE = [("api", 60), ("batch", 20), ("db", 14), ("cache", 6), ("admin", 2), ("vpn", 2), ("dns", 1), ("ntp", 1)]
TWO = [("floor1", 100), ("floor2", 50), ("printers", 10), ("cameras", 25), ("servers", 12), ("mgmt", 5)]
THREE = [("staff-wifi", 300), ("guest-wifi", 200), ("voip", 120), ("labs", 90), ("cctv", 40), ("servers", 30),
         ("printers", 14), ("mgmt", 6)]
FOUR = [("sales", 30), ("support", 31), ("eng", 62), ("finance", 6), ("hr", 6)]
FIVE = [("iot", 2), ("guest", 2), ("lab", 2), ("kiosk", 1), ("backup", 13), ("voice", 14)]


def told(needs):
    return ", ".join(f"{n} with {h} host{'s' if h > 1 else ''}" for n, h in needs[:-1]) + f" and {needs[-1][0]} with" \
        f" {needs[-1][1]} host{'s' if needs[-1][1] > 1 else ''}"


(FILES / "003").mkdir(parents=True, exist_ok=True)
with (FILES / "003" / "vlan_requests.csv").open("w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["VLAN name", "Hosts needed", "Requested by", "Notes"])
    owners = ["IT", "Facilities", "Telecom", "Research", "Security", "IT", "Facilities", "IT"]
    notes = ["laptops and phones", "visitors, captive portal", "desk phones", "lab benches", "cameras", "VMs",
             "", "switches and APs"]
    for (name, hosts), owner, note in zip(THREE, owners, notes):
        writer.writerow([name, hosts, owner, note])

CASES = {
    "001": ("10.20.30.0/24", ONE,
            "Can you carve up 10.20.30.0/24 for the new environment? We need subnets for " + told(ONE) + "."),
    "002": ("192.168.10.0/24", TWO,
            "We're re-addressing the branch office into 192.168.10.0/24. VLANs needed: " + told(TWO)
            + ". Will it all fit, and if so what does each get?"),
    "003": ("10.48.0.0/21", None,
            "Here are the VLAN requests for the new campus building, collected from each team (attached). We've been"
            " given 10.48.0.0/21. Please lay out the subnets."),
    "004": ("172.16.4.0/23", FOUR,
            "Subnet plan please for 172.16.4.0/23: " + told(FOUR) + "."),
    "005": ("10.0.9.0/26", FIVE,
            "small one: inside 10.0.9.0/26 I need " + told(FIVE) + ". what are the subnets?"),
}

inputs = {}
for case, (base, needs, prompt) in CASES.items():
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    if needs is None:
        use["files"] = {"vlan_requests.csv": "use-cases/files/003/vlan_requests.csv"}
        needs = request_sheet("003", "vlan_requests.csv")
        body = f'NEEDS = request_sheet("003", "vlan_requests.csv")\nEXPECTED = answer({base!r}, NEEDS)\n'
        names = "answer, check_answer, request_sheet"
    else:
        for n, h in needs:
            assert f"{n} with {h} host" in prompt, (case, n)
        body = f"# The block and the subnets the prompt asks for: (name, hosts).\nNEEDS = {needs!r}\n" \
               f"EXPECTED = answer({base!r}, NEEDS)\n"
        names = "answer, check_answer"
    inputs[case] = (base, needs)
    (task / f"use-cases/{case}.json").write_text(json.dumps(use, indent=2, ensure_ascii=False) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of zl166-ipv4-subnet-allocator: each subnet carved from {base}."""\n\n'
        f"from subnets import {names}\n\n{body}\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(base, needs))
assert answer(*inputs["002"]) == ["does not fit"]


def changes(label, block_size):
    def mistaken(base, needs):
        saved = allocate.block_size
        allocate.block_size = block_size
        try:
            return answer(base, needs)
        finally:
            allocate.block_size = saved
    found = [case for case, args in inputs.items() if mistaken(*args) != answer(*args)]
    assert found, label
    print(f"{label}: changes cases {found}")


def power_at_least(n, low=1):
    size = low
    while size < n:
        size *= 2
    return size


changes("network and broadcast addresses not subtracted", block_size=lambda h: power_at_least(h, 4))
changes("a /31 or /32 for one or two hosts", block_size=lambda h: power_at_least(h + 2, 1) if h > 2 else (1 if h == 1 else 2))
changes("one spare address for a gateway", block_size=lambda h: power_at_least(h + 3, 4))


def first_fit_in_order(base, needs):
    """Subnets placed in the order given, each at the next aligned address (no largest-first)."""
    from ipaddress import IPv4Network
    net = IPv4Network(base)
    cursor, end, made = int(net.network_address), int(net.broadcast_address) + 1, []
    for name, hosts in needs:
        size = allocate.block_size(hosts)
        cursor += -cursor % size
        if cursor + size > end:
            return ["does not fit"]
        made.append(f"{name}: {IPv4Network((cursor, 32 - size.bit_length() + 1))}, {size - 2} usable")
        cursor += size
    return sorted(made)


found = [c for c, a in inputs.items() if first_fit_in_order(*a) != answer(*a)]
assert found
print(f"placed in the order given: changes cases {found}")
found = [c for c, (b, n) in inputs.items()
         if first_fit_in_order(b, sorted(n, key=lambda x: -allocate.block_size(x[1]))) != answer(b, n)]
assert found
print(f"equal sizes in the order given, not alphabetical: changes cases {found}")
found = [c for c, (b, n) in inputs.items()
         if first_fit_in_order(b, sorted(n, key=lambda x: (allocate.block_size(x[1]), x[0]))) != answer(b, n)]
assert found
print(f"smallest first: changes cases {found}")
assert subnets.allocate_subnets is allocate.allocate_subnets
