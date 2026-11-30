"""read_pairs: what the model is shown must be one whole batch, in slot order, with honest hints."""

from . import rules
from .checks import result


def verify_input(value):
    if not rules.in_range(value.batch):
        return result(False, f"batch must be from 0 to {rules.BATCHES - 1}, not {value.batch}")
    return result(True, "the batch exists")


def verify_output(input_value, output_value, workspace):
    if output_value.batch != input_value.batch:
        return result(False, f"read batch {output_value.batch}, not the asked {input_value.batch}")
    if [pair.slot for pair in output_value.pairs] != rules.SLOTS:
        return result(False, "the batch must hold exactly the pairs p01 to p10, in order")
    for pair in output_value.pairs:
        if not pair.left.title.strip() or not pair.right.title.strip():
            return result(False, f"pair {pair.slot.value} has an empty title")
        expected = rules.title_overlap(pair.left.title, pair.right.title)
        if pair.title_overlap != expected:
            return result(
                False, f"pair {pair.slot.value}'s title_overlap is {pair.title_overlap}, the titles give {expected}"
            )
        for offer in (pair.left, pair.right):
            if offer.description is not None and len(offer.description) > rules.DESCRIPTION_CHARS:
                return result(False, f"pair {pair.slot.value} shows more than 300 characters of description")
    return result(True, f"batch {output_value.batch}: 10 pairs in slot order")
