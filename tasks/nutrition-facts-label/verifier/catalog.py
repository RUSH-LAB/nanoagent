"""list_ingredients: the bundled table's ids and names, in its order, with its sha256."""

from .checks import result
from .data import ingredients, sha256


def verify_input(value):
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    if output_value.data_sha256 != sha256():
        return result(False, "data_sha256 is not the sha256 of the bundled ingredient table")
    listed = [(item.id, item.name) for item in output_value.ingredients]
    expected = [(identifier, item["name"]) for identifier, item in ingredients().items()]
    if listed != expected:
        return result(False, "the ingredients are not the bundled table's ids and names, in its order")
    return result(True, f"{len(listed)} ingredients listed")
