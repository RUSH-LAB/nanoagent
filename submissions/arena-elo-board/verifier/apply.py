"""apply_battle's checks: the update is the Elo formula's, recomputed here."""

from contract import Outcome

from .checks import finite, result
from .elo import expected_score

SCORES = {Outcome.A_WINS: 1.0, Outcome.B_WINS: 0.0, Outcome.TIE: 0.5}
# The tool runs the same arithmetic in the same order, so its numbers match to the last bit; this
# leaves room only for a float printed and read back.
CLOSE = 1e-9


def verify_input(value):
    if not (finite(value.rating_a) and finite(value.rating_b)):
        return result(False, "ratings must be finite numbers")
    if not (finite(value.k_factor) and value.k_factor > 0):
        return result(False, f"k_factor must be a positive number, not {value.k_factor}")
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    score = SCORES[input_value.outcome]
    k = input_value.k_factor
    expected_a = expected_score(input_value.rating_a, input_value.rating_b)
    new_a = input_value.rating_a + k * (score - expected_a)
    new_b = input_value.rating_b + k * ((1 - score) - (1 - expected_a))
    for name, got, want in (
        ("expected_a", output_value.expected_a, expected_a),
        ("new_rating_a", output_value.new_rating_a, new_a),
        ("new_rating_b", output_value.new_rating_b, new_b),
    ):
        if not abs(got - want) <= CLOSE:
            return result(False, f"{name} is {got}, the Elo formula gives {want}")
    return result(True, "the update follows the Elo formula")
