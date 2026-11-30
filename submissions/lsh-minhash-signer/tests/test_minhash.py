import hashlib
from pathlib import Path

import pytest

from contract import SignatureInput
from plugin import compute_signature

P = 2**61 - 1


def sign(shingles, m=8, seed=0):
    return compute_signature(SignatureInput(shingles=shingles, num_hashes=m, seed=seed), Path("."))


def head(text):
    return int(hashlib.sha256(text.encode()).hexdigest()[:16], 16)


def by_hand(shingles, m, seed):
    out = []
    for i in range(m):
        a = head(f"a:{seed}:{i}") % (P - 1) + 1
        b = head(f"b:{seed}:{i}") % P
        out.append(min((a * (head(s) % P) + b) % P for s in set(shingles)))
    return out


def test_matches_the_formula_worked_by_hand():
    shingles = ["Module Assign Name", "Assign Name Constant", "Name Constant Assign"]
    assert sign(shingles, 6, 3).signature == by_hand(shingles, 6, 3)


def test_signature_has_one_entry_per_hash_function():
    made = sign(["a", "b"], 17)
    assert len(made.signature) == 17 and made.prime == P
    assert all(0 <= entry < P for entry in made.signature)


def test_is_deterministic_and_ignores_order_and_repeats():
    assert sign(["a", "b", "c"]) == sign(["c", "a", "b", "a", "c"])
    assert sign(["a", "b", "c"]) == sign(["a", "b", "c"])


def test_distinct_shingles_counts_the_set():
    assert sign(["a", "a", "b"]).distinct_shingles == 2


def test_different_seeds_give_different_signatures():
    assert sign(["a", "b", "c"], 8, 1).signature != sign(["a", "b", "c"], 8, 2).signature


def test_a_larger_set_never_raises_an_entry():
    small = sign(["a", "b"], 32).signature
    large = sign(["a", "b", "c", "d"], 32).signature
    assert all(big <= little for big, little in zip(large, small))


def test_a_single_shingle_and_a_single_hash_are_boundaries():
    made = sign(["only"], 1)
    assert made.signature == by_hand(["only"], 1, 0) and made.distinct_shingles == 1


def test_signatures_agree_more_for_more_similar_sets():
    base = [f"s{i}" for i in range(200)]
    near = base[:180] + [f"t{i}" for i in range(20)]
    far = [f"u{i}" for i in range(200)]
    m = 128
    anchor = sign(base, m).signature

    def agree(other):
        return sum(x == y for x, y in zip(anchor, sign(other, m).signature)) / m

    assert agree(near) > 0.6
    assert agree(far) < 0.1


def test_unicode_shingles_are_hashed_as_utf8():
    assert sign(["naïve", "日本語"], 4).signature == by_hand(["naïve", "日本語"], 4, 0)


@pytest.mark.parametrize("m", [0, -1])
def test_num_hashes_below_one_is_rejected(m):
    with pytest.raises(ValueError, match="at least 1"):
        sign(["a"], m)


def test_an_empty_shingle_set_is_rejected():
    with pytest.raises(ValueError, match="empty"):
        sign([])
