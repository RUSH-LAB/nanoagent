from slimconfig import build_output

import verifier
from contract import AllocateInput, AllocateOutput


def verdict(given, made):
    return verifier.verify_task(
        "allocate-ipv4-subnets", build_output(given, AllocateInput), build_output(made, AllocateOutput), None, "."
    )


def test_exact_allocation_and_forgery():
    given = {"base_cidr": "10.0.0.0/24", "requests": [{"id": "lab", "hosts": 60}, {"id": "ops", "hosts": 20}]}
    made = {
        "status": "allocated",
        "allocations": [
            {"id": "lab", "cidr": "10.0.0.0/26", "usable_hosts": 62},
            {"id": "ops", "cidr": "10.0.0.64/27", "usable_hosts": 30},
        ],
    }
    assert verdict(given, made)["valid"] is True
    forged = {
        "status": "allocated",
        "allocations": [made["allocations"][0] | {"usable_hosts": 100}, made["allocations"][1]],
    }
    assert verdict(given, forged)["valid"] is False


def test_infeasible_and_boundaries():
    given = {"base_cidr": "10.0.0.0/28", "requests": [{"id": "x", "hosts": 14}, {"id": "y", "hosts": 1}]}
    assert verdict(given, {"status": "infeasible", "allocations": []})["valid"] is True
    bad = build_output({"base_cidr": "10.0.0.1/24", "requests": [{"id": "x", "hosts": 1}]}, AllocateInput)
    assert verifier.verify_input("allocate_subnets", bad)["valid"] is False
