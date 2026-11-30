"""check_caption: what it says of a caption is what the verifier finds, fact by fact, in both pictures."""

from .checks import failing, read_caption, result, verify_pictures


def verify_input(value):
    return verify_pictures(value)


def verify_output(input_value, output_value, workspace):
    read, problem = read_caption(input_value.caption)
    if problem:
        expected = (False, False, False, [], [], True)
    else:
        first, second = failing(input_value.first, read), failing(input_value.second, read)
        expected = (not first, not second, not first and bool(second), first, second, False)
    returned = (
        output_value.true_of_first,
        output_value.true_of_second,
        output_value.tells_apart,
        output_value.fails_on_first,
        output_value.fails_on_second,
        bool(output_value.problem),
    )
    if returned != expected:
        return result(
            False, "the check is not what the caption's facts say of the pictures", caption=input_value.caption
        )
    return result(True, "the caption is checked", tells_apart=output_value.tells_apart)
