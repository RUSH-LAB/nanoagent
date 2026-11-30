import hashlib

from .checks import result

PRIME = 2**61 - 1
MOST_HASHES = 512
MOST_SHINGLES = 5000


def sha_int(text):
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:16], 16)


def expected_signature(shingles, num_hashes, seed):
    codes = sorted({sha_int(shingle) % PRIME for shingle in shingles})
    signature = []
    for index in range(num_hashes):
        a = sha_int(f"a:{seed}:{index}") % (PRIME - 1) + 1
        b = sha_int(f"b:{seed}:{index}") % PRIME
        signature.append(min((a * code + b) % PRIME for code in codes))
    return signature


def verify_input(value):
    if not value.shingles:
        return result(False, "shingles must not be empty")
    if len(value.shingles) > MOST_SHINGLES:
        return result(False, f"at most {MOST_SHINGLES} shingles are allowed")
    if any(not shingle for shingle in value.shingles):
        return result(False, "a shingle must not be an empty string")
    if not 1 <= value.num_hashes <= MOST_HASHES:
        return result(False, f"num_hashes must be between 1 and {MOST_HASHES}")
    return result(True, "input accepted")


def verify_output(input_value, output_value, workspace):
    problem = verify_input(input_value)
    if not problem["valid"]:
        return problem
    given = output_value.signature
    if len(given) != input_value.num_hashes:
        return result(False, f"signature has {len(given)} entries, expected {input_value.num_hashes}")
    if output_value.prime != PRIME:
        return result(False, f"prime must be {PRIME}")
    if any(not 0 <= entry < PRIME for entry in given):
        return result(False, "a signature entry is outside [0, p)")
    distinct = len(set(input_value.shingles))
    if output_value.distinct_shingles != distinct:
        return result(False, f"distinct_shingles must be {distinct}")
    expected = expected_signature(input_value.shingles, input_value.num_hashes, input_value.seed)
    wrong = [index for index in range(len(expected)) if given[index] != expected[index]]
    if wrong:
        score = 1 - len(wrong) / len(expected)
        return result(
            False, f"{len(wrong)} of {len(expected)} signature entries are wrong", score=score, first_wrong=wrong[0]
        )
    return result(True, "signature matches the recomputed MinHash", length=len(expected))


def verify_task(arguments, output, reference, workspace):
    return verify_output(arguments, output, workspace)
