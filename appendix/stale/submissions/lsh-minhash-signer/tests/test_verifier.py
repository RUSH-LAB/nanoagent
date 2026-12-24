from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, SignatureInput, Task, Tool
from plugin import compute_signature

ARGS = {"shingles": ["a b c", "b c d", "c d e"], "num_hashes": 8, "seed": 5}


def answer(arguments=ARGS):
    return plain_output(compute_signature(build_output(arguments, SignatureInput), Path(".")))


def verify_input(value):
    return verifier.verify_input("compute_signature", build_output(value, TOOLS[Tool.COMPUTE_SIGNATURE][0]))


def verify_output(arguments, output):
    given, made = TOOLS[Tool.COMPUTE_SIGNATURE]
    return verifier.verify_output("compute_signature", build_output(arguments, given), build_output(output, made), ".")


def verify_task(arguments, output):
    given, made = TASKS[Task.SIGN_SHINGLE_SET]
    return verifier.verify_task(
        "sign-shingle-set", build_output(arguments, given), build_output(output, made), None, "."
    )


def test_accepts_the_correct_signature():
    assert verify_task(ARGS, answer())["valid"] is True
    assert verify_output(ARGS, answer())["valid"] is True


def test_accepts_the_boundaries():
    single = {"shingles": ["x"], "num_hashes": 1, "seed": 0}
    assert verify_task(single, answer(single))["valid"] is True
    wide = {"shingles": ["x", "y"], "num_hashes": 512, "seed": 0}
    assert verify_task(wide, answer(wide))["valid"] is True


def test_repeats_do_not_change_the_verdict():
    repeated = ARGS | {"shingles": ARGS["shingles"] + ARGS["shingles"]}
    assert verify_task(repeated, answer(ARGS) | {"distinct_shingles": 3})["valid"] is True


def test_refuses_a_wrong_entry_with_partial_score():
    made = answer()
    made["signature"][2] += 1
    verdict = verify_task(ARGS, made)
    assert verdict["valid"] is False and verdict["score"] == pytest.approx(0.875)


def test_refuses_a_signature_of_the_wrong_length():
    made = answer()
    assert verify_task(ARGS, made | {"signature": made["signature"][:-1]})["valid"] is False
    assert verify_task(ARGS, made | {"signature": made["signature"] + [1]})["valid"] is False
    assert verify_task(ARGS, made | {"signature": []})["valid"] is False


def test_refuses_the_signature_of_other_arguments():
    other = answer(ARGS | {"seed": 6})
    assert verify_task(ARGS, other)["valid"] is False
    assert verify_task(ARGS, answer(ARGS | {"shingles": ["a b c", "b c d"]}))["valid"] is False


def test_refuses_a_sorted_signature():
    made = answer()
    made["signature"].sort()
    assert verify_task(ARGS, made)["valid"] is False


def test_refuses_a_wrong_prime_count_or_out_of_range_entry():
    made = answer()
    assert verify_task(ARGS, made | {"prime": 97})["valid"] is False
    assert verify_task(ARGS, made | {"distinct_shingles": 2})["valid"] is False
    assert verify_task(ARGS, made | {"signature": [-1] * 8})["valid"] is False
    assert verify_task(ARGS, made | {"signature": [2**61 - 1] * 8})["valid"] is False


@pytest.mark.parametrize(
    "value",
    [
        {"shingles": [], "num_hashes": 4, "seed": 0},
        {"shingles": [""], "num_hashes": 4, "seed": 0},
        {"shingles": ["a"], "num_hashes": 0, "seed": 0},
        {"shingles": ["a"], "num_hashes": 513, "seed": 0},
        {"shingles": ["a"] * 5001, "num_hashes": 4, "seed": 0},
    ],
)
def test_refuses_malformed_input(value):
    assert verify_input(value)["valid"] is False
    assert verify_task(value, answer(ARGS))["valid"] is False


def test_the_verdict_is_deterministic():
    made = answer()
    assert verify_task(ARGS, made) == verify_task(ARGS, made)
